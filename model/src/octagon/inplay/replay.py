"""Read-only event replay using frozen card inputs, ESPN packets and recorded fills.

Run from model/ with python -m octagon.inplay.replay. One observation per bout,
phase and round keeps frequently polled bouts from dominating that round.
"""

import argparse
import json
import sqlite3
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import pandas as pd

from octagon.eval.scorecard import published_pick
from octagon.inplay.live import fight_progress
from octagon.inplay.model import InplayModel
from octagon.inplay.train import metrics
from octagon.trading.guards import FILLED
from octagon.trading.ledger import dollars
from octagon.trading.names import orient
from octagon.trading.pnl import corner_names, session_results
from octagon.trading.signal import moneyline_probability, order_probability


def packets(directory, event_id):
    path = directory / "observations.jsonl"
    archives = sorted(directory.glob("observations.jsonl.[0-9]*"),
                      key=lambda p: int(p.suffix[1:]), reverse=True)
    for source in [*archives, path]:
        if not source.exists():
            continue
        with source.open() as stream:
            for line in stream:
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    if source == path and not line.endswith("\n"):
                        break  # The active journal can end in an in-flight write.
                    raise
                if entry["kind"] == "fight_feed":
                    packet = entry["data"]
                    if (packet.get("meta") or {}).get("event_id") == event_id and packet.get("success"):
                        yield packet


def break_and_live_samples(messages, mappings, model):
    """First usable packet per phase and round, using priors captured before the bell."""
    priors, started, samples = {}, set(), {}
    for packet in messages:
        for bout in packet["data"]:
            bid = bout.get("bout_id")
            mapping = mappings.get(bid)
            if not mapping:
                continue
            f1, f2 = mapping["f1"], mapping["f2"]
            way = orient(f1, f2, *corner_names(bout))
            if way is None:
                continue
            skill_value = mapping.get("p_skill") or mapping.get("probability_f1")
            if skill_value is None or mapping.get("scheduled_rounds") not in (3, 5):
                continue
            skill = Decimal(str(skill_value))
            card = Decimal(str(mapping["p_market"])) if mapping.get("p_market") else None
            if bout["status"] == "scheduled" and bid not in started:
                odds = [(bout.get(key) or {}).get("odds") for key in ("fighter_a", "fighter_b")]
                line = moneyline_probability(*(odds if way else reversed(odds)))
                pick = order_probability(skill, line, card)
                if pick:
                    priors[bid] = pick[0]
            if bout["status"] != "in_progress":
                continue
            started.add(bid)
            try:
                elapsed, a, b, phase = fight_progress(bout, f1, f2, orient)
                key = (bid, phase, bout["round"])
                if key in samples:
                    continue
                fallback = order_probability(skill, None, card)
                prior = float(priors.get(bid, fallback[0] if fallback else skill))
                prob = model.predict_progress(a, b, prior, elapsed, mapping["scheduled_rounds"])
            except ValueError:
                continue
            samples[key] = (prior, prob)
    return samples


def method_group(value):
    text = str(value or "").lower()
    if "decision" in text:
        return "DEC"
    if "submission" in text:
        return "SUB"
    if text in {"ko", "tko", "ko/tko", "knockout"}:
        return "KO/TKO"
    return None


def replay(directory: Path, reports: Path, model: InplayModel, event_id=None, mode="live"):
    db_path = (directory / "ledger.sqlite3").resolve()
    conn = sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        session = conn.execute(
            "SELECT * FROM sessions WHERE mode=? AND (? IS NULL OR event_id=?) "
            "ORDER BY created_at DESC LIMIT 1", (mode, event_id, event_id)).fetchone()
        if session is None:
            raise ValueError("No matching recorded session")
        results = {r["bout_id"]: {"winner": r["winner"]} if r["winner"] else {"split": True}
                   for r in conn.execute("SELECT * FROM results WHERE session_id=?", (session["id"],))}
        orders = [dict(r, cost_dollars=dollars(r["spent"])) for r in conn.execute(
            "SELECT * FROM orders WHERE session_id=?", (session["id"],))]
    finally:
        conn.close()
    config = json.loads(session["config"])
    mappings = {m["bout_id"]: m for m in config["mappings"]}
    card = pd.read_parquet(reports / f"card_predictions_{session['card_slug']}.parquet")
    card_date = str(card["date"].iat[0])
    trained_through = model.meta.get("date_max")
    if trained_through and trained_through >= card_date:
        raise ValueError("The in-play model training period overlaps the replayed card")
    finals = {}

    def feed():
        for packet in packets(directory, session["event_id"]):
            for bout in packet["data"]:
                if bout.get("status") == "final" and bout.get("method"):
                    finals[bout["bout_id"]] = bout
            yield packet

    samples = break_and_live_samples(feed(), mappings, model)
    scored = defaultdict(list)
    bouts = []
    for _, row in card.iterrows():
        matches = [(bid, m, direction) for bid, m in mappings.items()
                   if (direction := orient(row.f1_name, row.f2_name, m["f1"], m["f2"])) is not None]
        if len(matches) != 1:
            continue
        bid, m, direction = matches[0]
        winner = results.get(bid, {}).get("winner")
        if winner not in (m["f1"], m["f2"]):
            continue
        label = int(winner == (m["f1"] if direction else m["f2"]))
        final = finals.get(bid, {})
        actual_method = method_group(final.get("method"))
        end_round = final.get("round")
        pick, called, outcome = published_pick(row, row, (0.42, 0.58))
        bouts.append({"f1": row.f1_name, "f2": row.f2_name, "winner": winner,
                      "p_f1": row.p_f1_wins, "p_skill": row.get("p_skill"),
                      "pick": pick, "called": called, "pick_method": outcome["method"],
                      "pick_round": outcome["round"], "method": actual_method, "round": end_round,
                      "scheduled_rounds": int(row.scheduled_rounds)})
        for name in ("p_f1_wins", "p_skill", "p_market", "p_gbm", "p_lr"):
            prob = getattr(row, name, None)
            if pd.notna(prob):
                scored[name].append((label, prob))
    for (bid, phase, rnd), (prior, prob) in samples.items():
        winner = results.get(bid, {}).get("winner")
        if winner not in (mappings[bid]["f1"], mappings[bid]["f2"]):
            continue
        label = int(winner == mappings[bid]["f1"])
        scored[f"{phase} R{rnd}"].append((label, prob))
        scored[f"{phase} R{rnd} prior"].append((label, prior))
    phases = defaultdict(list)
    for order in orders:
        suffix = order["bout_id"].split(":")[1:2]
        phase = "prefight" if not suffix or suffix[0].startswith("p") else (
            "midround" if suffix[0].startswith("l") else "break")
        phases[phase].append(order)
    pnl = {}
    for phase, batch in {"all": orders, **phases}.items():
        pnl[phase] = session_results(batch, config["mappings"], results)
        pnl[phase]["placed_orders"] = len(batch)
        pnl[phase]["filled_orders"] = sum(
            o["status"] in FILLED and Decimal(o["filled_count"]) > 0 for o in batch)

    return {"event_id": session["event_id"], "card": session["card_slug"], "mode": mode,
            "card_date": card_date, "inplay_trained_through": trained_through,
            "frozen_bouts": len(card), "mapped_bouts": len(mappings), "scored_bouts": bouts,
            "scores": {k: metrics(*zip(*v)) for k, v in scored.items()}, "ledger": pnl}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, default=Path("trading-state"))
    parser.add_argument("--reports", type=Path, default=Path("reports"))
    parser.add_argument("--model", type=Path, default=Path("artifacts/inplay.json"))
    parser.add_argument("--event-id")
    parser.add_argument("--mode", choices=("paper", "demo", "live"), default="live")
    args = parser.parse_args()
    print(json.dumps(replay(args.state, args.reports, InplayModel.load(args.model),
                            args.event_id, args.mode), indent=2))


if __name__ == "__main__":
    main()
