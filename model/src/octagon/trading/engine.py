"""Event-budget coordinator. In-play execution runs only when a model is attached.

Production (real-money) orders run only in ``live`` mode, which requires an
explicitly live-enabled production client and a hard per-event dollar cap.

Every decision requires a freshly observed ESPN bout, explicit market identity,
current exchange metadata and executable depth. A ledger reservation is durable
before an order can leave the process. Budget is spread across the card: each
fight still to be decided gets a slice of the money left, scaled by edge
strength. Missed or partly filled orders are retried (bounded) while the edge lasts.

The probability comes from ``signal`` (sportsbook line plus a skill nudge) and
every order has to pass ``guards`` (no longshots, no falling prices, never both
sides of a fight).
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
import threading
import time
import uuid
from dataclasses import replace
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

from octagon.inplay.live import BREAK_STATUS, fight_progress, held_without_threat
from octagon.trading.guards import (
    OTHER_SIDE, PriceTape, expensive_reason, falling_price_reason, held_side, longshot_reason,
)
from octagon.trading.kalshi import KalshiClient, KalshiOrderBook, KalshiTransportError
from octagon.trading.ledger import Ledger
from octagon.trading.names import identifies, orient, rules_name_fight
from octagon.trading.pnl import bout_result, card_winner, corner_names, session_results
from octagon.trading.risk import (
    CENT, RiskPolicy, bout_allowance, decimal, edge_of, money, required_edge, size_candidate,
    taker_fee,
)
from octagon.trading.signal import lag_block_reason, moneyline_probability, order_probability

READINESS_REASONS = [
    "No independently verified Kalshi trading edge: live orders can lose the whole budget.",
    "Orders bet the sportsbook line nudged by the skill model, and abstain with no line.",
    "No longshots under the price floor, no falling prices mid-fight, never both sides of a fight.",
    "Historical sportsbook backtests do not establish profitable Kalshi execution.",
    "Paper fills are simulations; demo fills use Kalshi's separate test environment.",
]
IDENTIFIER = re.compile(r"^[A-Za-z0-9_-]{1,160}$")
# How often the worker looks again: quickly while a fight can be live.
IDLE_DECISION_SECONDS = 2.0
LIVE_DECISION_SECONDS = 1.0
# Kalshi's start time is in UTC and is sometimes a placeholder a day early,
# while the card carries the local date. Two days covers both; a rematch never
# happens that soon.
MARKET_DAYS = 2
MAX_MARKETS = 30
# An unchanged fight packet is still journaled this often, to show the feed was alive.
FEED_HEARTBEAT_SECONDS = 60.0


def timestamp(value: Any) -> float:
    if not isinstance(value, str):
        raise ValueError("Missing source timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (ValueError, OverflowError):
        raise ValueError("Invalid source timestamp") from None
    if parsed.tzinfo is None:
        raise ValueError("Timestamp must include a timezone")
    return parsed.timestamp()


def age_is_valid(value: Any, now: float, maximum: float) -> bool:
    try:
        age = now - timestamp(value)
    except ValueError:
        return False
    return -2 <= age <= maximum


def _probability(value, label: str) -> Decimal:
    try:
        probability = decimal(value)
    except (ValueError, ArithmeticError):
        raise ValueError(f"A finite {label} probability is required") from None
    if not 0 < probability < 1:
        raise ValueError(f"A finite {label} probability is required")
    return probability


def rest_quotes(payload: dict) -> dict[str, tuple[Decimal, Decimal]]:
    """Read a standalone current REST book without mixing it with WS deltas."""
    book = payload.get("orderbook_fp")
    if not isinstance(book, dict):
        raise ValueError("Kalshi fixed-point order book unavailable")
    best = {}
    for side in ("yes", "no"):
        levels = book.get(side + "_dollars")
        if not isinstance(levels, list) or not levels:
            raise ValueError("Two-sided market liquidity is required")
        parsed = []
        for row in levels:
            if not isinstance(row, list) or len(row) != 2:
                raise ValueError("Malformed order book")
            price, count = map(decimal, row)
            if not 0 < price < 1 or count <= 0:
                raise ValueError("Invalid order-book level")
            parsed.append((price, count))
        if len({p for p, _ in parsed}) != len(parsed):
            raise ValueError("Duplicate order-book price")
        best[side] = max(parsed)
    if best["yes"][0] + best["no"][0] > 1:
        raise ValueError("Crossed order book")
    return {"yes": (1 - best["no"][0], best["no"][1]),
            "no": (1 - best["yes"][0], best["yes"][1])}


class TradingEngine:
    def __init__(self, ledger: Ledger, client: KalshiClient, *, mode: str = "paper",
                 policy: RiskPolicy | None = None, record=None,
                 max_budget: Decimal | None = None, inplay=None,
                 prefight_path: Path | None = None):
        if mode not in {"paper", "demo", "live"}:
            raise ValueError("Mode must be paper, demo or live")
        if mode == "demo" and client.environment != "demo":
            raise ValueError("Demo orders must use the demo exchange")
        if mode == "live":
            if client.environment != "production" or getattr(client, "live_enabled", False) is not True:
                raise ValueError("Live mode requires a live-enabled production client")
            if max_budget is None:
                raise ValueError("Live mode requires a hard maximum event budget")
        self.max_budget = money(max_budget) if max_budget is not None else None
        self.ledger, self.client, self.mode = ledger, client, mode
        # Order and fill records can lag an IOC acknowledgement by a moment.
        # Re-read briefly before pausing; never resubmit.
        self.reconcile_delays: tuple[float, ...] = (0.5, 1.0, 1.5)
        self.sleep = time.sleep
        # Between-rounds model (None = pre-fight only, the default).
        self.inplay = inplay
        self.prefight_path = prefight_path
        self.prefight: dict[str, dict] = self._load_prefight()
        self.prefight_checked: dict[str, float] = {}
        self.break_seen: dict[tuple[str, int], float] = {}
        # The last pre-fight pick per market: the in-play model's prior.
        self.picks: dict[str, tuple[Decimal, str]] = {}
        # Validated market details per ticker: (when fetched, market, fee multiplier).
        self._contexts: dict[str, tuple[float, dict, Decimal]] = {}
        # Latest live stats for the bout being priced, for the control check.
        self.live_stats: tuple[dict, dict] | None = None
        # Monotonic time of the last order attempt per attempt family.
        self.last_attempt: dict[str, float] = {}
        self.policy = policy or RiskPolicy()
        self.tape = PriceTape(self.policy.price_window_seconds)
        self.record = record or (lambda kind, data: None)
        self.running = threading.Event()
        self.lock = threading.RLock()
        self.control_lock = threading.RLock()
        self.stop_generation = 0
        self.instance_id = str(uuid.uuid4())
        self.feed_lock = threading.RLock()
        self.book_lock = threading.RLock()
        self.book = KalshiOrderBook()
        self.feed: dict | None = None
        self.feed_received: float | None = None
        self.feed_connected = False
        self._feed_mark: str | None = None
        self._feed_recorded = 0.0
        self.market_connected = False
        self.market_received: float | None = None
        self.market_stream_required = False
        self.decisions: list[dict] = []
        self.message = "Ready. Enter an amount on the dashboard to start."
        self.session_id: str | None = None
        self.config: dict | None = None
        # ESPN results for this session's bouts, kept in the ledger for the tally.
        self.results: dict[str, dict] = {}
        self.started_bouts: set[str] = set()
        # Settled profit once it passes policy.protect_profit_at, else None.
        self.protected: Decimal | None = None
        old = self.ledger.latest(mode)
        if old:
            self.session_id = old["id"]
            self.config = json.loads(old["config"])
            self.results = self.ledger.results(self.session_id)
            self.started_bouts = self.ledger.started_bouts(self.session_id)
            self.message = "Recovered journal. Paused after restart; reconcile before starting."

    def configure(self, request: dict, card: dict, *, skip_invalid: bool = False) -> dict:
        """Save an event's budget and markets. The session stays stopped.

        ``skip_invalid`` leaves out a fight whose market cannot be validated
        right now (the one-click start uses it, and ``extend`` picks the fight
        up later). Without it any invalid fight rejects the whole request.
        """
        with self.lock:
            if self.running.is_set():
                raise ValueError("Stop the session before changing its budget or mappings")
            for field in ("card_slug", "espn_event_id"):
                if not IDENTIFIER.fullmatch(str(request.get(field, ""))):
                    raise ValueError(f"Invalid {field}")
            if request["card_slug"] != card.get("slug"):
                raise ValueError("Card identity mismatch")
            budget = money(request["budget_dollars"])
            if not 0 < budget <= 1_000_000:
                raise ValueError("Budget must be between $0.01 and $1,000,000")
            if self.max_budget is not None and budget > self.max_budget:
                raise ValueError(f"Budget exceeds this service's hard cap of ${self.max_budget}")
            mappings = request.get("mappings")
            if not isinstance(mappings, list) or not 1 <= len(mappings) <= MAX_MARKETS:
                raise ValueError(f"Configure between 1 and {MAX_MARKETS} individual winner markets")
            mapped, problem = [], None
            for mapping in mappings:
                try:
                    mapped.append(self._mapped(mapping, card, mapped))
                except (ValueError, RuntimeError) as exc:
                    if not skip_invalid:
                        raise
                    problem = exc
            if not mapped:
                raise problem or ValueError("No fights can be traded right now.")
            config = {
                "card_slug": request["card_slug"], "espn_event_id": request["espn_event_id"],
                "budget_dollars": str(budget), "card_date": str(card["date"]),
                "mappings": mapped,
            }
            # Never drop unresolved exposure by switching events.
            if self.session_id and any(o["reserved"] for o in self.ledger.orders(self.session_id)):
                raise ValueError("Resolve pending orders before reconfiguring")
            self.session_id = self.ledger.configure(config, self.mode)
            self.config = config
            self.decisions = []
            self.picks = {}
            self._contexts = {}
            self.results = self.ledger.results(self.session_id)
            self.started_bouts = self.ledger.started_bouts(self.session_id)
            self.message = "Configured and paused. Budget is a spending ceiling, not a target."
            self.record("configuration", config)
            return self.status()

    def extend(self, mappings: list[dict], card: dict) -> list[str]:
        """Add fights to the current session without stopping it. Returns their tickers.

        For a market Kalshi lists after Start. The budget, the existing fights
        and every order are untouched, and each new fight passes the same
        checks as at Start. One that fails is skipped and tried again later.
        """
        with self.lock:
            if (not self.config or not self.session_id
                    or card.get("slug") != self.config["card_slug"]):
                return []
            current = self.config["mappings"]
            added: list[dict] = []
            for mapping in mappings:
                if len(current) + len(added) >= MAX_MARKETS:
                    break
                try:
                    added.append(self._mapped(mapping, card, current + added))
                except (ValueError, RuntimeError):
                    continue
            if not added:
                return []
            config = {**self.config, "mappings": current + added}
            self.ledger.configure(config, self.mode)
            self.config = config
            tickers = [m["ticker"] for m in added]
            self.record("session_extended", {"tickers": tickers})
            return tickers

    def _mapped(self, mapping: dict, card: dict, taken: list[dict]) -> dict:
        """One requested fight, checked against the card and its Kalshi market."""
        if mapping.get("confirmed") is not True:
            raise ValueError("Confirm each market's winner, event and settlement rules")
        f1, f2 = mapping.get("f1"), mapping.get("f2")
        bout = next((b for b in card["bouts"] if (b["f1"], b["f2"]) == (f1, f2)), None)
        if bout is None or not f1 or not f2 or f1 == f2:
            raise ValueError("Mapped fighters must exactly match the selected model card")
        if mapping.get("yes_fighter") not in (f1, f2):
            raise ValueError("YES fighter must be one of the two fighters")
        ticker, bout_id = mapping.get("ticker", ""), mapping.get("bout_id", "")
        if not IDENTIFIER.fullmatch(ticker) or not IDENTIFIER.fullmatch(bout_id):
            raise ValueError("Invalid Kalshi ticker or ESPN bout ID")
        if any(ticker == m["ticker"] or bout_id == m["bout_id"] or (f1, f2) == (m["f1"], m["f2"])
               for m in taken):
            raise ValueError("Each fight and market can be mapped only once")
        p_skill = _probability(bout.get("p_skill"), "skill-model")
        card_line = bout.get("p_market")
        if card_line is not None:
            card_line = str(_probability(card_line, "market"))
        market = self.client.get_market(ticker)
        self._validate_identity(market, mapping)
        return {key: mapping[key] for key in (
            "ticker", "bout_id", "f1", "f2", "yes_fighter", "confirmed"
        )} | {"p_skill": str(p_skill),
              # The card's saved line. The live ESPN line wins when present.
              "p_market": card_line,
              "f1_ufc_fights": bout.get("f1_ufc_fights"),
              "scheduled_rounds": bout.get("scheduled_rounds"),
              "f2_ufc_fights": bout.get("f2_ufc_fights"),
              "market_identity": self._market_identity(market)}

    @staticmethod
    def _market_identity(market: dict) -> str:
        fields = {key: market.get(key) for key in (
            "ticker", "event_ticker", "market_type", "yes_sub_title", "no_sub_title",
            "title", "subtitle", "rules_primary", "rules_secondary",
        )}
        return hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()

    @staticmethod
    def _validate_identity(market: dict, mapping: dict):
        if market.get("ticker") != mapping["ticker"] or market.get("market_type") != "binary":
            raise ValueError("Expected the exact binary winner market")
        if market.get("mve_collection_ticker") or market.get("mve_selected_legs"):
            raise ValueError("Combo markets require joint probabilities and are unsupported")
        opponent = mapping["f2"] if mapping["yes_fighter"] == mapping["f1"] else mapping["f1"]
        if not identifies(str(market.get("yes_sub_title", "")), mapping["yes_fighter"], opponent):
            raise ValueError("Market YES label does not identify the selected fighter")
        if not market.get("rules_primary") or not market.get("event_ticker"):
            raise ValueError("Market settlement rules and event identity are required")
        if not rules_name_fight(market["rules_primary"], mapping["f1"], mapping["f2"]):
            raise ValueError("Market rules must name both fighters in this bout")

    def update_feed(self, message: dict):
        with self.feed_lock:
            self.feed = copy.deepcopy(message)
            self.feed_received = time.monotonic()
            self.feed_connected = True
            # Persist terminal observations even while paused and even if later
            # source packets regress to 'scheduled'.
            if self.config and self.session_id and isinstance(message, dict):
                if (message.get("meta") or {}).get("event_id") == self.config["espn_event_id"]:
                    self._record_results(message.get("data") or [])
                    for bout in message.get("data") or []:
                        if not isinstance(bout, dict) or bout.get("status") == "scheduled":
                            continue
                        if self.inplay is not None and bout.get("status") == "in_progress":
                            bid = str(bout.get("bout_id"))
                            if bid not in self.started_bouts:
                                self.ledger.record_start(self.session_id, bid)
                                self.started_bouts.add(bid)
                            round_k = bout.get("round")
                            if bout.get("status_detail") == BREAK_STATUS and isinstance(round_k, int):
                                self.break_seen.setdefault((str(bout.get("bout_id")), round_k),
                                                           time.monotonic())
                            continue
                        self.ledger.block_bout(self.session_id, str(bout.get("bout_id")),
                                               "Bout observed started or unavailable")
        if self._feed_is_news(message):
            self.record("fight_feed", message)

    def _feed_is_news(self, message) -> bool:
        """Journal a fight packet when its content changed, or once a minute.

        The gateway sends one a second and most repeat the last. Writing them
        all filled the journal in under an hour, so a full card rotated its
        own early fights out before anyone could study them.
        """
        meta = message.get("meta") if isinstance(message, dict) else None
        mark = (meta or {}).get("fingerprint") or hashlib.sha256(json.dumps(
            message.get("data") if isinstance(message, dict) else message,
            sort_keys=True, default=str).encode()).hexdigest()
        now = time.monotonic()
        if mark == self._feed_mark and now - self._feed_recorded < FEED_HEARTBEAT_SECONDS:
            return False
        self._feed_mark, self._feed_recorded = mark, now
        return True

    def _record_results(self, bouts: list):
        """Keep each mapped bout's ESPN result, under the card's fighter names."""
        mapped = {m["bout_id"]: m for m in self.config["mappings"]}
        for bout in bouts:
            mapping = mapped.get(str(bout.get("bout_id"))) if isinstance(bout, dict) else None
            if mapping is None or bout.get("status") != "final":
                continue
            f1_is_a = orient(mapping["f1"], mapping["f2"], *corner_names(bout))
            if f1_is_a is None:
                continue
            result = bout_result(bout, card_winner(bout, mapping["f1"], mapping["f2"], f1_is_a))
            if result and self.results.get(mapping["bout_id"]) != result:
                self.ledger.record_result(self.session_id, mapping["bout_id"], result)
                self.results[mapping["bout_id"]] = result

    def disconnect_feed(self):
        with self.feed_lock:
            self.feed_connected = False
            self.feed_received = None

    def update_book(self, message: dict):
        with self.book_lock:
            changed = self.book.apply(message)
            if changed:
                self.market_received = time.monotonic()
            self.market_connected = True
        self.record("market_feed", message)

    def disconnect_book(self):
        with self.book_lock:
            self.book.disconnect()
            self.market_connected = False
            self.market_received = None

    def config_version(self) -> str | None:
        if not self.config or not self.session_id:
            return None
        return hashlib.sha256(json.dumps(
            {"session": self.session_id, "config": self.config, "instance": self.instance_id,
             "control_epoch": self.stop_generation},
            sort_keys=True
        ).encode()).hexdigest()

    def start(self, *, session_id: str | None = None, config_version: str | None = None) -> dict:
        with self.control_lock:
            generation = self.stop_generation
        with self.lock:
            if not self.config or not self.session_id:
                raise ValueError("Configure an event first")
            if session_id is not None and session_id != self.session_id:
                raise ValueError("Session changed; review and save the event configuration again")
            if config_version is not None and config_version != self.config_version():
                raise ValueError("Budget or mappings changed; review and save the configuration again")
            if any(o["reserved"] for o in self.ledger.orders(self.session_id)):
                raise ValueError("Unresolved order reservation: reconcile before starting")
            if self.mode != "paper":
                # Fail closed if the account already has positions or orders in
                # these markets; local budgets cannot account for manual activity.
                # Completed/attempted bouts can never be traded again, including
                # after settlement. Preflight account checks apply to remaining
                # bouts; settling an earlier winner must not prevent resuming.
                attempted = {o["ticker"] for o in self.ledger.orders(self.session_id)}
                tickers = {m["ticker"] for m in self.config["mappings"]} - attempted
                orders = self.client.list_orders(status="resting")
                positions = self.client.list_positions()
                if any(o.get("ticker") in tickers for o in orders):
                    raise ValueError("Cancel existing resting orders in these markets first")
                own_positions = {ticker: Decimal(0) for ticker in tickers}
                for own_order in self.ledger.orders(self.session_id):
                    if own_order["status"] in {"demo_filled", "filled"} and own_order["ticker"] in tickers:
                        own_positions[own_order["ticker"]] += decimal(own_order["filled_count"]) * (
                            1 if own_order["side"] == "yes" else -1
                        )
                observed_positions = {ticker: Decimal(0) for ticker in tickers}
                for position in positions:
                    if position.get("ticker") in tickers:
                        observed_positions[position["ticker"]] = decimal(position.get("position_fp"))
                if observed_positions != own_positions:
                    raise ValueError("Account holdings differ from the journal; reconcile account activity")
                self.client.get_balance()
            with self.control_lock:
                if generation != self.stop_generation:
                    raise ValueError("Start was canceled by Stop; review the session before resuming")
                self.running.set()
                self.message = self._running_message()
            return self.status()

    def _running_message(self) -> str:
        text = (f"{self.mode.title()} session running. "
                + ("In-fight reprices from the live clock and stats."
                   if self.inplay is not None else "In-progress bouts remain blocked."))
        if self.protected is not None:
            text += (f" Protecting winnings: up ${self.protected:.2f} on finished fights, "
                     f"so the rest bets {self.policy.protected_stake_share:.0%} size and needs "
                     f"{self.policy.protected_min_edge * 100:.0f}¢ of edge.")
        return text

    def _protected_profit(self, orders: list[dict]) -> Decimal | None:
        """Profit on finished fights once it reaches protect_profit_at of the budget."""
        share = self.policy.protect_profit_at
        event = self.ledger.event(self.session_id)
        if share <= 0 or not event:
            return None
        profit = decimal(session_results(orders, self.config["mappings"],
                                         self.results)["profit_dollars"])
        return profit if profit >= decimal(event["budget_dollars"]) * share else None

    def stop(self) -> dict:
        # Set before acquiring the tick lock so a slow read cannot delay the stop.
        with self.control_lock:
            self.stop_generation += 1
            self.running.clear()
            self.message = "Stopped. Pending IOC results remain reserved until reconciled."
        return self.status()

    def _feed_reason(self, mapping: dict, now: float) -> str | None:
        bout, reason = self._feed_bout(mapping, now)
        if reason:
            return reason
        started = (bout.get("status") != "scheduled" or bout.get("winner") or bout.get("method")
                   or (bout.get("fighter_a") or {}).get("winner")
                   or (bout.get("fighter_b") or {}).get("winner")
                   or (bout.get("round") or 0) > 0)
        if started:
            if self.inplay is not None and bout.get("status") == "in_progress":
                return "Bout in progress; waiting for a usable live clock and stats"
            self.ledger.block_bout(self.session_id, mapping["bout_id"],
                                   "No validated in-play model; bout started or finished")
            return "No validated in-play model; bout started or finished"
        return self._card_reason(mapping, now, need_history=True)

    def _card_reason(self, mapping: dict, now: float, *, need_history: bool) -> str | None:
        try:
            card_date = datetime.fromisoformat(self.config["card_date"]).date()
        except ValueError:
            return "Invalid model card date"
        if abs((datetime.fromtimestamp(now, timezone.utc).date() - card_date).days) > 1:
            return "Model card is not dated for the current event window"
        if need_history:
            for key in ("f1_ufc_fights", "f2_ufc_fights"):
                history = mapping.get(key)
                if (not isinstance(history, int) or isinstance(history, bool)
                        or history < self.policy.min_ufc_fights):
                    return "Insufficient fighter history for this trading policy"
        return None

    def _feed_bout(self, mapping: dict, now: float) -> tuple[dict | None, str | None]:
        """The exact, fresh, identity-checked ESPN bout, or why it is unusable."""
        if not self.config or not self.session_id:
            return None, "No configured event"
        blocked = self.ledger.blocked(self.session_id, mapping["bout_id"])
        if blocked:
            return None, blocked
        with self.feed_lock:
            message, received, connected = copy.deepcopy(self.feed), self.feed_received, self.feed_connected
        if not connected or received is None or time.monotonic() - received > self.policy.max_feed_age_seconds:
            return None, "Live fight feed disconnected or stale"
        if not isinstance(message, dict) or message.get("success") is not True:
            return None, "Live fight feed reports an error"
        meta = message.get("meta") or {}
        if meta.get("event_id") != self.config["espn_event_id"]:
            return None, "Live event does not match the budgeted ESPN event"
        if meta.get("event_status") not in {"scheduled", "in_progress"}:
            return None, "Event is finished or unavailable"
        if not age_is_valid(meta.get("captured_at"), now, self.policy.max_feed_age_seconds):
            return None, "Gateway timestamp stale or invalid"
        if not age_is_valid(meta.get("espn_updated_at"), now, self.policy.max_source_age_seconds):
            return None, "ESPN source timestamp missing, stale or invalid"
        bouts = [b for b in message.get("data", []) if b.get("bout_id") == mapping["bout_id"]]
        if len(bouts) != 1:
            return None, "Exact ESPN bout identity not found"
        bout = bouts[0]
        if orient(mapping["f1"], mapping["f2"], *corner_names(bout)) is None:
            return None, "ESPN fighter identities do not match the model card"
        if bout.get("status") == "scheduled" and mapping["bout_id"] in self.started_bouts:
            return None, "Previously observed this bout in progress"
        return bout, None

    def _bout_status(self, bout_id: str) -> str | None:
        with self.feed_lock:
            data = (self.feed or {}).get("data") if isinstance(self.feed, dict) else None
        matches = [b for b in data or [] if isinstance(b, dict) and b.get("bout_id") == bout_id]
        return matches[0].get("status") if len(matches) == 1 else None

    def _inplay_inputs(self, mapping: dict, now: float) -> tuple[str, Decimal, str, int, str]:
        """(attempt key, P(f1), prior source, round, phase) from the latest live bout."""
        bout, reason = self._feed_bout(mapping, now)
        if reason:
            raise ValueError(reason)
        elapsed, stats_1, stats_2, phase = fight_progress(
            bout, mapping["f1"], mapping["f2"], orient)
        if phase == "live" and self.mode != "paper":
            raise ValueError("Mid-round probabilities are paper-only; waiting for the round break")
        self.live_stats = (stats_1, stats_2)
        scheduled = mapping.get("scheduled_rounds")
        if scheduled not in (3, 5):
            raise ValueError("Scheduled rounds unknown; in-fight trading needs 3 or 5")
        if elapsed >= scheduled:
            raise ValueError("Final round finished; awaiting the result")
        round_k = int(elapsed) if phase == "break" else int(bout["round"])
        if phase == "break":
            seen = self.break_seen.get((mapping["bout_id"], round_k))
            if seen is None or time.monotonic() - seen < self.policy.min_break_seconds:
                raise ValueError("Break just started; waiting for round totals to settle")
            if time.monotonic() - seen > self.policy.max_break_seconds:
                raise ValueError("Too late in the break; the next round may already be live")
            key = f'{mapping["bout_id"]}:r{round_k}'
        elif phase == "live":
            key = f'{mapping["bout_id"]}:l{round_k}'
        else:
            raise ValueError("Unknown fight phase")
        p_prior, source = self._prior(mapping)
        card_reason = self._card_reason(mapping, now, need_history=True)
        if card_reason:
            raise ValueError(card_reason)
        p_f1 = self.inplay.predict_progress(
            stats_1, stats_2, float(p_prior), elapsed, scheduled)
        # Never act on near-certainty, and keep sizing in exact 4 dp decimals.
        p_f1 = min(max(p_f1, 0.01), 0.99)
        return key, decimal(f"{p_f1:.4f}"), source, round_k, phase

    @staticmethod
    def _skill(mapping: dict) -> Decimal:
        # Sessions saved before the line-based signal stored one frozen number.
        value = mapping.get("p_skill") or mapping.get("probability_f1")
        if value is None:
            raise ValueError("No model probability for this fight")
        return decimal(value)

    def _line(self, mapping: dict) -> tuple[Decimal | None, Decimal | None]:
        """Vig-free P(f1 wins): (ESPN's live moneyline, the card's saved line)."""
        card = decimal(mapping["p_market"]) if mapping.get("p_market") else None
        with self.feed_lock:
            data = (self.feed or {}).get("data") if isinstance(self.feed, dict) else None
            bout = copy.deepcopy(next((b for b in data or [] if isinstance(b, dict)
                                       and b.get("bout_id") == mapping["bout_id"]), None))
        f1_is_a = orient(mapping["f1"], mapping["f2"], *corner_names(bout)) if bout else None
        if f1_is_a is None:
            return None, card
        odds = [(bout.get(key) or {}).get("odds") for key in ("fighter_a", "fighter_b")]
        return moneyline_probability(*(odds if f1_is_a else reversed(odds))), card

    def _pick(self, mapping: dict) -> tuple[Decimal, str] | None:
        """(P(f1 wins), line source) the bot would bet right now, or None with no line."""
        return order_probability(self._skill(mapping), *self._line(mapping))

    def _prior(self, mapping: dict) -> tuple[Decimal, str]:
        """Where the in-play model starts: the last pre-fight pick."""
        pick = self.picks.get(mapping["ticker"])
        if pick is None:
            # On restart the current ESPN quote may already reflect this round.
            card_line = decimal(mapping["p_market"]) if mapping.get("p_market") else None
            pick = order_probability(self._skill(mapping), None, card_line)
        return pick if pick is not None else (self._skill(mapping), "skill model")

    def _remember_prefight(self, mapping: dict, status: str | None):
        """While a bout is still scheduled, keep its pick and its last Kalshi mid.

        The pick is the in-play prior. The mid is the closing price the
        scorecard measures fills against.
        """
        if status != "scheduled":
            return
        # Keep status and line from the same feed packet across a bell update.
        with self.feed_lock:
            bout, reason = self._feed_bout(mapping, time.time())
            if reason or bout.get("status") != "scheduled" or (bout.get("round") or 0) > 0:
                return
            pick = self._pick(mapping)
            if pick is not None:
                self.picks[mapping["ticker"]] = pick
        ticker, now = mapping["ticker"], time.monotonic()
        last = self.prefight_checked.get(ticker)
        if last is not None and now - last < self.policy.prefight_capture_seconds:
            return
        self.prefight_checked[ticker] = now
        try:
            quotes = rest_quotes(self.client.get_orderbook(ticker))
        except (ValueError, RuntimeError):
            return
        # Every price the bot sees goes on the tape, so the falling-price
        # check at the opening bell knows where the price was before it.
        self.tape.add(ticker, now, quotes["yes"][0], quotes["no"][0])
        yes_ask, yes_bid = quotes["yes"][0], 1 - quotes["no"][0]
        if not 0 < yes_bid <= yes_ask < 1 or yes_ask - yes_bid > self.policy.max_spread:
            return
        p_yes = (yes_ask + yes_bid) / 2
        p_f1 = p_yes if mapping["yes_fighter"] == mapping["f1"] else 1 - p_yes
        self.prefight[ticker] = {"p_f1": str(p_f1), "at": time.time()}
        self._save_prefight()
        self.record("prefight_price", {"ticker": ticker, "p_f1": str(p_f1),
                                       "yes_bid": str(yes_bid), "yes_ask": str(yes_ask)})

    def _sample_price(self, mapping: dict):
        """Keep a live bout's price history current even when no order is due."""
        ticker, now = mapping["ticker"], time.monotonic()
        last = self.tape.last_sample(ticker)
        if last is not None and now - last < self.policy.price_sample_seconds:
            return
        try:
            quotes = rest_quotes(self.client.get_orderbook(ticker))
        except (ValueError, RuntimeError):
            return
        self.tape.add(ticker, now, quotes["yes"][0], quotes["no"][0])

    def _load_prefight(self) -> dict[str, dict]:
        if self.prefight_path is None or not self.prefight_path.exists():
            return {}
        try:
            raw = json.loads(self.prefight_path.read_text())
            return {k: {"p_f1": str(decimal(v["p_f1"])), "at": float(v["at"])} for k, v in raw.items()}
        except (ValueError, KeyError, TypeError):
            return {}

    def _save_prefight(self):
        if self.prefight_path is None:
            return
        tmp = self.prefight_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.prefight))
        tmp.replace(self.prefight_path)

    def _market_context(self, mapping: dict) -> tuple[dict, Decimal]:
        """The market's validated details and fee multiplier.

        Its rules, fee schedule and the exchange status change rarely, and
        fetching all four records for every fight on every pass made one pass
        over a card take about ten seconds, too slow to reach a live fight
        inside a break. They are reused for a few seconds. The price is never
        cached, and the closing time is checked against the clock every time.
        """
        ticker = mapping["ticker"]
        cached = self._contexts.get(ticker)
        if cached and time.monotonic() - cached[0] < self.policy.market_context_seconds:
            market, multiplier = cached[1], cached[2]
            if timestamp(market.get("close_time")) - time.time() <= self.policy.close_buffer_seconds:
                raise ValueError("Market is closed or too close to closing")
            return market, multiplier
        market, multiplier = self._fetch_market_context(mapping)
        self._contexts[ticker] = (time.monotonic(), market, multiplier)
        return market, multiplier

    def _fetch_market_context(self, mapping: dict) -> tuple[dict, Decimal]:
        market = self.client.get_market(mapping["ticker"])
        self._validate_identity(market, mapping)
        if self._market_identity(market) != mapping["market_identity"]:
            raise ValueError("Market rules or identity changed; reconfirm while paused")
        if market.get("status") != "active" or market.get("result"):
            raise ValueError("Market is not open for trading")
        if market.get("is_provisional"):
            raise ValueError("Provisional markets are unsupported")
        if decimal(market.get("notional_value_dollars", "1")) != 1:
            raise ValueError("Only $1 binary contracts are supported")
        now = time.time()
        if timestamp(market.get("open_time")) > now:
            raise ValueError("Market is not open yet")
        if timestamp(market.get("close_time")) - now <= self.policy.close_buffer_seconds:
            raise ValueError("Market is closed or too close to closing")
        occurrence = datetime.fromtimestamp(timestamp(market.get("occurrence_datetime")), timezone.utc).date()
        card_date = datetime.fromisoformat(self.config["card_date"]).date()
        if abs((occurrence - card_date).days) > MARKET_DAYS:
            raise ValueError("Kalshi occurrence date does not match the model card")
        event = self.client.get_event(market["event_ticker"])
        # Single-fight winner series only. Method, round and combo markets
        # cannot reuse an unconditional winner probability.
        if event.get("series_ticker") != "KXUFCFIGHT":
            raise ValueError("Only verified KXUFCFIGHT winner-series markets are supported")
        series = self.client.get_series(event["series_ticker"])
        fee_type = event.get("fee_type_override") or series.get("fee_type")
        multiplier = event.get("fee_multiplier_override")
        if multiplier is None:
            multiplier = series.get("fee_multiplier")
        if fee_type not in {"quadratic", "quadratic_with_maker_fees"}:
            raise ValueError("Unsupported or missing exchange fee schedule")
        multiplier = decimal(multiplier)
        if not 0 < multiplier <= 10:
            raise ValueError("Unsupported fee multiplier")
        exchange = self.client.get_exchange_status()
        index = market.get("exchange_index", 0)
        if index == 0:
            active = exchange.get("trading_active")
        else:
            shards = exchange.get("exchange_index_statuses") or []
            active = next((s.get("trading_active") for s in shards
                           if s.get("exchange_index") == index), False)
        if active is not True:
            raise ValueError("Exchange trading is paused or status is unknown")
        self.record("market_context", {"market": market, "event": event, "series": series,
                                       "exchange": exchange})
        return market, multiplier

    def tick(self):
        if not self.running.is_set() or not self.lock.acquire(blocking=False):
            return
        try:
            if not self.config or not self.session_id:
                return
            orders = self.ledger.orders(self.session_id)
            if any(o["reserved"] for o in orders):
                # Also manages resting bids: pulls stale ones, books their fills.
                if self._confirm_open_orders() or not self.running.is_set():
                    if self.running.is_set():
                        self.message = ("Confirming the last order with Kalshi. "
                                        "No new order until it clears.")
                    return
                orders = self.ledger.orders(self.session_id)
                self.message = self._running_message()  # confirmed: back to normal
            protected = self._protected_profit(orders)
            if (protected is None) != (self.protected is None):
                self.protected = protected
                self.message = self._running_message()
            self.protected = protected
            decisions = []
            for mapping in self.config["mappings"]:
                if not self.running.is_set():
                    break
                decision = {"ticker": mapping["ticker"],
                            "bout": f'{mapping["f1"]} vs {mapping["f2"]}',
                            "action": "skip", "reason": ""}
                decisions.append(decision)
                status = self._bout_status(mapping["bout_id"])
                self._remember_prefight(mapping, status)
                in_fight = self.inplay is not None and status == "in_progress"
                mid_round = False
                try:
                    if in_fight:
                        self._sample_price(mapping)
                        family, p_f1, source, round_k, phase = self._inplay_inputs(
                            mapping, time.time())
                        mid_round = phase == "live"
                        decision.update(phase=(f"live round {round_k}" if mid_round
                                               else f"after round {round_k}"),
                                        prior=source, p_f1=float(p_f1))
                        family, attempt = self._next_attempt(
                            orders, family, kind=phase,
                            label=(f"during round {round_k}" if mid_round
                                   else f"in the break after round {round_k}"))
                    else:
                        reason = self._feed_reason(mapping, time.time())
                        if reason:
                            raise ValueError(reason)
                        pick = self._pick(mapping)
                        if pick is None:
                            raise ValueError("No sportsbook line; pre-fight orders abstain")
                        p_f1, source = pick
                        decision.update(phase="pre-fight", line=source, p_f1=float(p_f1),
                                        event_id=self.config["espn_event_id"])
                        resting = self._resting_order(orders, mapping)
                        if resting is not None:
                            raise ValueError(self._tend_resting(resting, mapping, p_f1))
                        family, attempt = self._next_attempt(
                            orders, mapping["bout_id"], kind="prefight", label="before the fight")
                    market, multiplier = self._market_context(mapping)
                    # Price and depth come from the REST book, even if the socket is down.
                    began = time.monotonic()
                    book_payload = self.client.get_orderbook(mapping["ticker"])
                    quotes = rest_quotes(book_payload)
                    self.record("quote", {"ticker": mapping["ticker"], "book": book_payload})
                    self.market_connected = True
                    self.market_received = time.monotonic()
                    if time.monotonic() - began > self.policy.max_book_age_seconds:
                        raise ValueError("Market quote retrieval was too slow")
                    spread = quotes["yes"][0] + quotes["no"][0] - 1
                    self.tape.add(mapping["ticker"], time.monotonic(),
                                  quotes["yes"][0], quotes["no"][0])
                    decision["yes_bid"] = str(1 - quotes["no"][0])
                    decision["yes_ask"] = str(quotes["yes"][0])
                    p_yes = p_f1 if mapping["yes_fighter"] == mapping["f1"] else 1 - p_f1
                    candidate = self._choose(
                        mapping, orders, quotes, spread, p_yes, multiplier,
                        in_fight=in_fight, mid_round=mid_round)
                    if self.mode != "paper":
                        balance = self.client.get_balance()
                        if decimal(balance.get("balance")) / 100 < candidate.reserved_cost:
                            raise ValueError("Insufficient account cash for price plus fee reservation")
                    if in_fight:
                        # Still the same break with the same inputs, after the quote.
                        if self._inplay_inputs(mapping, time.time())[0] != family:
                            raise ValueError("The break ended while quoting")
                    else:
                        reason = self._feed_reason(mapping, time.time())
                        if reason:
                            raise ValueError(reason)
                    if self.ledger.blocked(self.session_id, mapping["bout_id"]):
                        raise ValueError("Bout finished or became unavailable")
                    if (not self.running.is_set() or time.monotonic() - began > 5
                            or timestamp(market["close_time"]) - time.time()
                            <= self.policy.close_buffer_seconds):
                        raise ValueError("Stopped, quote expired, or market is closing")
                    client_id = self.ledger.reserve(self.session_id, attempt, mapping["ticker"], candidate)
                    self.last_attempt[family] = time.monotonic()
                    decision.update({"side": candidate.side,
                                     "probability": float(candidate.probability),
                                     "price_dollars": str(candidate.price),
                                     "contracts": candidate.count,
                                     "cost_dollars": str(candidate.estimated_cost),
                                     "fee_dollars": str(candidate.estimated_cost - candidate.price * candidate.count),
                                     "edge": float(candidate.net_edge),
                                     "event_id": self.config["espn_event_id"]})
                    # Stop can arrive between reservation and dispatch.
                    if not self.running.is_set():
                        self.ledger.finish(client_id, Decimal(0), Decimal(0), "canceled")
                        raise ValueError("Stopped before submission")
                    if self.mode == "paper":
                        self.ledger.finish(client_id, candidate.estimated_cost,
                                           Decimal(candidate.count), "paper_filled")
                        decision.update(action="paper", reason="Simulated fill; no exchange order sent")
                    elif candidate.maker:
                        self._submit_resting(client_id, mapping, candidate)
                        decision.update(action=self.mode, resting=True,
                                        reason=(f"Bid {candidate.price * 100:.0f}¢ for "
                                                f"{candidate.count} posted; it waits up to "
                                                f"{self.policy.maker_rest_seconds:.0f}s for a seller"))
                    else:
                        self._submit_demo(client_id, mapping, candidate)
                        decision.update(action=self.mode,
                                        reason=f"{self.mode.title()} order submitted; inspect its ledger status")
                    orders = self.ledger.orders(self.session_id)
                    if any(o["reserved"] and o["status"] != "resting" for o in orders):
                        self.message = ("Confirming the last order with Kalshi. "
                                        "No new order until it clears.")
                        break
                except (ValueError, RuntimeError) as exc:
                    # The client exposes sanitized RuntimeErrors, never raw bodies.
                    decision["reason"] = str(exc)
            self.decisions = decisions
            self.record("decisions", decisions)
        except Exception:
            self.running.clear()
            self.message = "Internal trading error. Paused; inspect the journal and reconcile."
            raise
        finally:
            self.lock.release()

    @property
    def decision_interval(self) -> float:
        """How often the worker may look again. Live repricing checks every second."""
        return LIVE_DECISION_SECONDS if self.inplay is not None else IDLE_DECISION_SECONDS

    def _next_attempt(self, orders: list[dict], base: str, *, kind: str,
                      label: str) -> tuple[str, str]:
        """(attempt family, unique ledger key) for the next try, or why not yet.

        Pre-fight keys: "<bout>", "<bout>:p2", ... Breaks: "<bout>:r<k>".
        Live rounds: "<bout>:l<k>". Every key shares the fight's budget caps.
        """
        if kind == "prefight":
            limit, wait, marker = (self.policy.max_prefight_attempts,
                                   self.policy.prefight_retry_seconds, base + ":p")
        elif kind == "break":
            limit, wait, marker = (self.policy.max_break_attempts,
                                   self.policy.break_retry_seconds, base + ":")
        elif kind == "live":
            limit, wait, marker = (self.policy.max_live_attempts,
                                   self.policy.live_retry_seconds, base + ":")
        else:
            raise ValueError("Unknown attempt kind")
        tries = sum(1 for o in orders if o["bout_id"] == base or o["bout_id"].startswith(marker))
        if tries >= limit:
            raise ValueError(f"Already tried {tries} times {label}")
        last = self.last_attempt.get(base)
        if last is not None and time.monotonic() - last < wait:
            raise ValueError(f"Waiting {wait - (time.monotonic() - last):.0f}s before trying "
                             f"again {label}")
        if tries == 0:
            return base, base
        return base, f"{marker}{tries + 1}"

    def _budget_room(self, orders: list[dict], mapping: dict, in_fight: bool,
                     event: dict) -> dict:
        """Inputs for risk.bout_allowance: this fight's share of what is left."""
        budget = decimal(event["budget_dollars"])
        remaining = decimal(event["remaining_dollars"])

        def used(order):
            return decimal(order["cost_dollars"]) + decimal(order["reserved_dollars"])

        def fight(order):
            return order["bout_id"].split(":")[0]

        def is_break(order):
            # ":l" is a live-round attempt. Both share the in-fight budget.
            return ":r" in order["bout_id"] or ":l" in order["bout_id"]

        open_bouts = set()
        for m in self.config["mappings"]:
            if self.ledger.blocked(self.session_id, m["bout_id"]):
                continue
            if in_fight or self._bout_status(m["bout_id"]) in (None, "scheduled"):
                open_bouts.add(m["bout_id"])
        open_bouts.add(mapping["bout_id"])
        phase = [o for o in orders if is_break(o) == in_fight]
        if in_fight or self.inplay is None:
            phase_available = remaining
        else:
            # Keep part of the budget for between-rounds trades.
            cap = budget * (1 - self.policy.inplay_reserve)
            phase_available = min(remaining, max(Decimal(0), cap - sum(map(used, phase), Decimal(0))))
        return {
            "budget": budget, "remaining": remaining, "phase_available": phase_available,
            "phase_pool": phase_available + sum(
                (used(o) for o in phase if fight(o) in open_bouts), Decimal(0)),
            "open_bouts": len(open_bouts),
            "phase_bout_spent": sum((used(o) for o in phase if fight(o) == mapping["bout_id"]),
                                    Decimal(0)),
            "bout_spent": sum((used(o) for o in orders if fight(o) == mapping["bout_id"]),
                              Decimal(0)),
        }

    def _choose(self, mapping: dict, orders: list[dict], quotes: dict, spread: Decimal,
                p_yes: Decimal, multiplier: Decimal, *, in_fight: bool, mid_round: bool):
        """The order that clears the edge, the guards and the budget, or why none does."""
        event = self.ledger.event(self.session_id)
        room = self._budget_room(orders, mapping, in_fight, event)
        owned = held_side(orders, mapping["ticker"])
        policy, stake_share = self.policy, Decimal(1)
        if self.protected is not None:
            stake_share = policy.protected_stake_share
            policy = replace(policy, min_net_edge=max(policy.min_net_edge,
                                                      policy.protected_min_edge))
        best, refusal = None, None
        for side, probability in (("yes", p_yes), ("no", 1 - p_yes)):
            price, depth = quotes[side]
            unit_cost, edge, kelly = edge_of(probability, price, multiplier, self.policy)
            allowance = bout_allowance(kelly=kelly, policy=policy, unit_cost=unit_cost,
                                       stake_share=stake_share, **room)
            if best is None or edge > best[1]:
                best = (side, edge, probability, unit_cost, allowance, price)
            if edge < required_edge(price, policy):
                continue
            # The two asks sum to at least $1, so at most one side has an edge.
            refusal = self._guard(mapping, side, probability, price, spread, multiplier,
                                  owned, in_fight=in_fight, mid_round=mid_round)
            if refusal:
                continue
            candidate = size_candidate(
                side=side, probability=probability, price=price, depth=depth,
                spread=spread, allowance=allowance,
                fee_multiplier=multiplier, policy=policy,
            )
            if candidate:
                return candidate
        if not in_fight and self._may_rest(mapping):
            candidate = self._resting_candidate(mapping, orders, quotes, spread, p_yes,
                                                multiplier, room, owned, policy, stake_share)
            if candidate:
                return candidate
        raise ValueError(refusal or self._no_trade_reason(mapping, spread, *best, policy=policy))

    def _may_rest(self, mapping: dict) -> bool:
        """Resting bids: live or demo, before the fight, with the rule on."""
        return (self.policy.maker_orders and self.mode != "paper"
                and hasattr(self.client, "create_resting_order")
                and self._bout_status(mapping["bout_id"]) in (None, "scheduled"))

    def _resting_candidate(self, mapping: dict, orders: list[dict], quotes: dict,
                           spread: Decimal, p_yes: Decimal, multiplier: Decimal, room: dict,
                           owned: str | None, policy: RiskPolicy, stake_share: Decimal):
        """A post-only bid one cent above the best bid that clears the edge at the maker fee."""
        for side, probability in (("yes", p_yes), ("no", 1 - p_yes)):
            ask = quotes[side][0]
            bid = 1 - quotes[OTHER_SIDE[side]][0]
            price = bid + CENT if bid + CENT < ask else bid
            if not 0 < price < ask:
                continue
            unit_cost, edge, kelly = edge_of(probability, price, multiplier, self.policy,
                                             maker=True)
            if edge < required_edge(price, policy):
                continue
            if self._guard(mapping, side, probability, price, spread, multiplier, owned,
                           in_fight=False, mid_round=False):
                continue
            allowance = bout_allowance(kelly=kelly, policy=policy, unit_cost=unit_cost,
                                       stake_share=stake_share, **room)
            candidate = size_candidate(
                side=side, probability=probability, price=price,
                depth=Decimal(policy.max_contracts), spread=spread, allowance=allowance,
                fee_multiplier=multiplier, policy=policy, maker=True,
            )
            if candidate:
                return candidate
        return None

    def _resting_order(self, orders: list[dict], mapping: dict) -> dict | None:
        return next((o for o in orders if o["status"] == "resting" and o["reserved"]
                     and o["bout_id"].split(":")[0] == mapping["bout_id"]), None)

    def _tend_resting(self, order: dict, mapping: dict, p_f1: Decimal) -> str:
        """Keep a resting bid only while its edge lasts; say what it is doing."""
        price = decimal(order["price"])
        side_is_f1 = (order["side"] == "yes") == (mapping["yes_fighter"] == mapping["f1"])
        probability = p_f1 if side_is_f1 else 1 - p_f1
        _, multiplier = self._market_context(mapping)
        _, edge, _ = edge_of(probability, price, multiplier, self.policy, maker=True)
        policy = self.policy
        if self.protected is not None:
            policy = replace(policy, min_net_edge=max(policy.min_net_edge,
                                                      policy.protected_min_edge))
        name = self._side_name(mapping, order["side"])
        if edge < required_edge(price, policy):
            self._cancel_resting(order, "edge gone")
            return (f"Pulled the {price * 100:.0f}¢ bid on {name}: edge now "
                    f"{edge * 100:+.1f}¢")
        return (f"Bid {price * 100:.0f}¢ on {name} is resting "
                f"(edge {edge * 100:+.1f}¢); waiting for a seller")

    def _rest_expired(self, order: dict) -> bool:
        placed = datetime.fromisoformat(order["created_at"]).replace(tzinfo=timezone.utc)
        return time.time() - placed.timestamp() > self.policy.maker_rest_seconds + 5

    def _cancel_resting(self, order: dict, why: str):
        """Ask Kalshi to pull a resting bid; its fills are booked on reconcile."""
        try:
            self.client.cancel_order(order["exchange_order_id"], ticker=order["ticker"])
            self.record("resting_canceled", {"id": order["id"], "why": why})
        except KalshiTransportError:
            pass  # Kalshi's own expiry still ends it; reconcile books the result.
        try:
            self._reconcile_one(order)
        except KalshiTransportError:
            pass

    def _submit_resting(self, client_id: str, mapping: dict, candidate):
        """Post the bid. A post-only cross or other definite refusal costs nothing."""
        expires = int(time.time() + self.policy.maker_rest_seconds)
        try:
            result = self.client.create_resting_order(
                mapping["ticker"], candidate.side, candidate.price, candidate.count,
                client_id, expires)
        except KalshiTransportError as exc:
            if not exc.ambiguous and exc.status_code in {400, 401, 403, 404, 422, 429}:
                self.ledger.finish(client_id, Decimal(0), Decimal(0), "rejected")
                self.message = self._running_message()
            else:
                self.ledger.mark_unknown(client_id)
                self.message = ("Confirming the last order with Kalshi. "
                                "No new order until it clears.")
            return
        except Exception:
            self.ledger.mark_unknown(client_id)
            self.message = ("Confirming the last order with Kalshi. "
                            "No new order until it clears.")
            return
        self.ledger.mark_resting(client_id, result.get("order_id"))
        local = next(o for o in self.ledger.orders(self.session_id) if o["id"] == client_id)
        try:
            self._reconcile_one(local)  # filled at once, or already gone
        except KalshiTransportError:
            pass

    def _guard(self, mapping: dict, side: str, probability: Decimal, price: Decimal,
               spread: Decimal, multiplier: Decimal, owned: str | None, *,
               in_fight: bool, mid_round: bool) -> str | None:
        """Why an order with an edge is still refused. See ``guards``."""
        if owned == OTHER_SIDE[side]:
            return (f"Sticking with {self._side_name(mapping, owned)}; "
                    "never both sides of a fight")
        reason = longshot_reason(price, self.policy)
        if reason:
            return reason
        if not in_fight:
            return self._lag_reason(mapping, side, probability, price, spread, multiplier)
        reason = (expensive_reason(price, self.policy)
                  or falling_price_reason(self.tape, mapping["ticker"], side, price,
                                          time.monotonic(), self.policy, mid_round=mid_round))
        return reason or self._controlled_reason(mapping, side)

    def _lag_reason(self, mapping: dict, side: str, probability: Decimal, price: Decimal,
                    spread: Decimal, multiplier: Decimal) -> str | None:
        """Optional rule: only buy when Kalshi also lags the sportsbook."""
        if not self.policy.venue_lag:
            return None
        live, card = self._line(mapping)
        line_f1 = live if live is not None else card
        if line_f1 is None:
            return "Venue-lag rule is on and this bout has no sportsbook price"
        side_is_f1 = (side == "yes") == (mapping["yes_fighter"] == mapping["f1"])
        return lag_block_reason(
            probability, line_f1 if side_is_f1 else 1 - line_f1, price, spread,
            taker_fee(price, 1, multiplier),
            min_lag=self.policy.min_venue_lag, max_gap=self.policy.max_book_gap,
        )

    def _controlled_reason(self, mapping: dict, side: str) -> str | None:
        """Refuse a fighter who is being controlled and has no finish path."""
        if not self.live_stats:
            return None
        first, second = self.live_stats
        mine_is_first = (side == "yes") == (mapping["yes_fighter"] == mapping["f1"])
        mine, theirs = (first, second) if mine_is_first else (second, first)
        if not held_without_threat(mine, theirs):
            return None
        return (f"Staying off {self._side_name(mapping, side)}; "
                "being controlled with no finishing threat")

    @staticmethod
    def _side_name(mapping: dict, side: str) -> str:
        yes, f1, f2 = mapping["yes_fighter"], mapping["f1"], mapping["f2"]
        return yes if side == "yes" else (f2 if yes == f1 else f1)

    def _no_trade_reason(self, mapping: dict, spread: Decimal, side: str, edge: Decimal,
                         probability: Decimal, unit_cost: Decimal, allowance: Decimal,
                         price: Decimal, *, policy: RiskPolicy | None = None) -> str:
        policy = policy or self.policy
        yes, f1, f2 = mapping["yes_fighter"], mapping["f1"], mapping["f2"]
        name = yes if side == "yes" else (f2 if yes == f1 else f1)
        view = (f"model {probability:.0%} on {name} vs {unit_cost * 100:.0f}¢ all-in, "
                f"edge {edge * 100:+.1f}¢")
        needed = required_edge(price, policy)
        if edge < needed:
            dog = " as the underdog" if needed > policy.min_net_edge else ""
            return f"No edge: {view} (needs {needed * 100:.0f}¢{dog})"
        if spread > policy.max_spread:
            return f"Spread {spread * 100:.0f}¢ too wide; {view}"
        if allowance < unit_cost:
            smaller = " (smaller stakes while protecting winnings)" if self.protected is not None else ""
            return f"This fight's budget share is used{smaller}; {view}"
        return f"Not enough contracts offered; {view}"

    def _submit_demo(self, client_id: str, mapping: dict, candidate):
        acknowledged = False
        try:
            result = self.client.create_ioc_order(
                mapping["ticker"], candidate.side, candidate.price, candidate.count, client_id
            )
            acknowledged = True
            order_id = result.get("order_id")
            self.ledger.mark_unknown(client_id, order_id)
            for delay in (*self.reconcile_delays, None):
                if self._reconcile_one(next(o for o in self.ledger.orders(self.session_id)
                                            if o["id"] == client_id)):
                    break
                if delay is not None:
                    self.sleep(delay)
        except KalshiTransportError as exc:
            if not acknowledged and not exc.ambiguous and exc.status_code in {400, 401, 403, 404, 422, 429}:
                self.ledger.finish(client_id, Decimal(0), Decimal(0), "rejected")
                self.message = "Exchange rejected the order. No spend."
            else:
                self.ledger.mark_unknown(client_id)
                self.message = ("Confirming the last order with Kalshi. "
                                "No new order until it clears.")
        except ValueError:
            self.running.clear()
            self.message = "Order records disagree with Kalshi. Paused until that is reviewed."
            raise
        except Exception:
            self.ledger.mark_unknown(client_id)
            self.message = ("Confirming the last order with Kalshi. "
                            "No new order until it clears.")

    def _confirm_open_orders(self) -> bool:
        """Read reserved orders again. True when one is still in doubt.

        A resting bid is not in doubt. It is pulled once its time is up or its
        fight is no longer scheduled; otherwise its fills are booked as they come.
        """
        if not self.session_id:
            return False
        for order in self.ledger.orders(self.session_id):
            if not order["reserved"] or self.mode == "paper":
                continue
            try:
                if order["status"] == "resting":
                    status = self._bout_status(order["bout_id"].split(":")[0])
                    if status not in (None, "scheduled"):
                        self._cancel_resting(order, "fight started")
                    elif self._rest_expired(order):
                        self._cancel_resting(order, "time up")
                    else:
                        self._reconcile_one(order)
                    continue
                self._reconcile_one(order)
            except KalshiTransportError:
                return True
            except (ValueError, RuntimeError):
                self.running.clear()
                self.message = "Order records disagree with Kalshi. Paused until that is reviewed."
                return True
            except Exception:
                return True
        return any(o["reserved"] and o["status"] != "resting"
                   for o in self.ledger.orders(self.session_id))

    def _reconcile_one(self, local: dict) -> bool:
        if local["exchange_order_id"]:
            order = self.client.get_order(local["exchange_order_id"])
        else:
            order = self.client.find_order_by_client_id(local["id"], ticker=local["ticker"])
        if order is None:
            return self._release_if_never_arrived(local)
        if order.get("client_order_id") != local["id"] or order.get("ticker") != local["ticker"]:
            raise ValueError("Exchange order identity mismatch")
        self._validate_direction(order, local["side"])
        if order.get("status") not in {"executed", "canceled"}:
            return False
        filled = decimal(order.get("fill_count_fp"))
        remaining = decimal(order.get("remaining_count_fp"))
        # A canceled order (an IOC's unfilled part, or a resting bid pulled or
        # expired) can fill no further, whatever count it shows as remaining.
        if remaining != 0 and order.get("status") != "canceled":
            return False
        if decimal(order.get("initial_count_fp")) != local["count"]:
            raise ValueError("Exchange order size mismatch")
        # Aggregate order cost semantics are ambiguous for sell-YES/buy-NO.
        # Reconstruct cash debit from individually identified, complete fills.
        fills = self.client.list_fills(order["order_id"])
        spent, quantity, seen = Decimal(0), Decimal(0), set()
        for fill in fills:
            fill_id = fill.get("fill_id")
            if not fill_id or fill_id in seen:
                raise ValueError("Duplicate or missing fill identity")
            seen.add(fill_id)
            if (fill.get("order_id") != order["order_id"]
                    or fill.get("ticker", fill.get("market_ticker")) != local["ticker"]):
                raise ValueError("Fill identity mismatch")
            self._validate_direction(fill, local["side"])
            count, yes_price, fee = (decimal(fill.get(key)) for key in
                                     ("count_fp", "yes_price_dollars", "fee_cost"))
            price = yes_price if local["side"] == "yes" else 1 - yes_price
            if count <= 0 or not 0 < price <= decimal(local["price"]) or fee < 0:
                raise ValueError("Fill price, quantity or fee violates the reserved order")
            spent += count * price + fee
            quantity += count
        if quantity != filled:
            return False  # REST fill records may lag the final order record.
        if (filled == 0 and spent != 0) or (filled > 0 and spent <= 0):
            raise ValueError("Exchange fill and charge disagree")
        self.ledger.finish(local["id"], spent, filled,
                           ("demo_filled" if self.mode == "demo" else "filled") if filled else "unfilled",
                           order.get("order_id"))
        return True

    def _release_if_never_arrived(self, local: dict) -> bool:
        """Free a reservation whose order provably never reached Kalshi.

        A request that times out before Kalshi takes it leaves nothing to find,
        and its reservation would otherwise hold back every later order for
        the rest of the night. It is released only when all of these hold:
        Kalshi never returned an order id, the order has stayed unfindable for
        ``lost_order_seconds``, and the account's position in that market is
        exactly what the ledger's confirmed fills add up to, so the order
        cannot have filled.
        """
        if local["exchange_order_id"]:
            return False
        placed = datetime.fromisoformat(local["created_at"]).replace(tzinfo=timezone.utc)
        if time.time() - placed.timestamp() < self.policy.lost_order_seconds:
            return False
        ticker = local["ticker"]
        held = sum((decimal(p.get("position_fp")) for p in self.client.list_positions(ticker=ticker)
                    if p.get("ticker") == ticker), Decimal(0))
        confirmed = sum((decimal(o["filled_count"]) * (1 if o["side"] == "yes" else -1)
                         for o in self.ledger.orders(self.session_id)
                         if o["ticker"] == ticker and o["status"] in {"filled", "demo_filled"}),
                        Decimal(0))
        if held != confirmed:
            return False
        self.ledger.finish(local["id"], Decimal(0), Decimal(0), "unfilled")
        self.record("order_never_arrived", {"id": local["id"], "ticker": ticker})
        return True

    @staticmethod
    def _validate_direction(record: dict, side: str):
        if record.get("outcome_side") != side or record.get("book_side") != (
            "bid" if side == "yes" else "ask"
        ):
            raise ValueError("Exchange order direction mismatch or unavailable")

    def reconcile(self) -> dict:
        with self.lock:
            if self.running.is_set():
                raise ValueError("Stop before reconciliation")
            if self.session_id:
                for order in self.ledger.orders(self.session_id):
                    if order["reserved"]:
                        if self.mode == "paper":
                            # A crash before recording a simulated fill has no
                            # exchange exposure, so safely cancel the paper attempt.
                            self.ledger.finish(order["id"], Decimal(0), Decimal(0), "canceled")
                        else:
                            self._reconcile_one(order)
            pending = self.session_id and any(o["reserved"] for o in self.ledger.orders(self.session_id))
            self.message = ("Still awaiting definitive exchange records; reservation retained."
                            if pending else "Reconciled. Session remains paused.")
            return self.status()

    def status(self) -> dict:
        # Feed state uses its own lock; it must keep updating during REST calls.
        with self.feed_lock:
            feed = copy.deepcopy(self.feed)
            fresh = (self.feed_connected and self.feed_received is not None
                     and time.monotonic() - self.feed_received <= self.policy.max_feed_age_seconds)
        visible_feed = None
        if isinstance(feed, dict) and feed.get("success") is True:
            meta = feed.get("meta") or {}
            visible_feed = {
                "event_id": meta.get("event_id"), "event_name": meta.get("event_name"),
                "status": meta.get("event_status"), "updated_at": meta.get("espn_updated_at"),
                "fights": [{"bout_id": b.get("bout_id"), "status": b.get("status"),
                            "fighter_a": (b.get("fighter_a") or {}).get("name", ""),
                            "fighter_b": (b.get("fighter_b") or {}).get("name", "")}
                           for b in feed.get("data") or [] if isinstance(b, dict)],
            }
            fresh = fresh and age_is_valid(meta.get("espn_updated_at"), time.time(),
                                          self.policy.max_source_age_seconds)
        else:
            fresh = False
        orders = self.ledger.orders(self.session_id) if self.session_id else []
        return {"mode": self.mode, "running": self.running.is_set(),
                "config_version": self.config_version(),
                "feed_connected": bool(fresh), "market_connected": (
                    self.market_connected and self.market_received is not None
                ),
                "event": self.ledger.event(self.session_id) if self.session_id else None,
                "readiness": {"live_enabled": self.mode == "live", "reasons": READINESS_REASONS},
                "in_fight_enabled": self.inplay is not None,
                "protecting_profit": (str(self.protected.quantize(Decimal("0.01")))
                                      if self.protected is not None else None),
                "max_budget_dollars": str(self.max_budget) if self.max_budget is not None else None,
                "decisions": list(self.decisions),
                "orders": orders,
                "results": (session_results(orders, self.config["mappings"], self.results)
                            if self.config else None),
                "feed": visible_feed, "message": self.message}
