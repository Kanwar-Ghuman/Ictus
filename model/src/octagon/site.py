"""Put a finished card's results on the deployed site.

The live gateway calls this when ESPN says the event is over. It fills the
published pick file and pushes that one file, the same way a new prediction does.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from octagon.config import project_root
from octagon.trading.names import orient
from octagon.trading.pnl import SPLIT_RESULT, card_winner, corner_names


def picks_path() -> Path:
    return project_root().parent / "frontend" / "public" / "picks.json"


def publish_card_results(message: dict) -> bool:
    """Fill the published picks once the live event is over.

    Returns True when this snapshot is finished with, so the caller stops
    asking. A fight that is final but still has no winner is left for the
    next snapshot.
    """
    if not _event_is_over(message):
        return False
    bouts = [bout for bout in (message.get("data") or []) if isinstance(bout, dict)]
    target = picks_path()
    if not target.is_file():
        return True
    card = json.loads(target.read_text(encoding="utf-8"))
    updated, waiting = apply_card_results(card, bouts)
    if waiting:
        return False
    if updated == card:
        return True
    target.write_text(json.dumps(updated, indent=2) + "\n", encoding="utf-8")
    post_site_file(target, "Post the fight card results.")
    return True


def apply_card_results(card: dict, bouts: list[dict]) -> tuple[dict, bool]:
    """Copy of the card with finished fights filled in.

    The second value is True when a fight on this card is final but ESPN has
    not named a winner yet.
    """
    fights = []
    waiting = False
    for fight in card.get("fights") or []:
        filled, pending = _fill_fight(fight, bouts)
        fights.append(filled)
        waiting = waiting or pending
    return {**card, "fights": fights}, waiting


def post_site_file(path: Path, message: str) -> None:
    """Commit and push one site file.

    Only that file is committed. The push waits until it is the only commit
    main is ahead by, so an unrelated local commit is not published with it.
    """
    repo = path.resolve().parents[2]
    rel = str(path.resolve().relative_to(repo))

    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(args, cwd=repo, capture_output=True, text=True)

    branch = run("git", "branch", "--show-current")
    if branch.returncode != 0 or branch.stdout.strip() != "main":
        print(f"Saved {rel}. It goes on the site when main is pushed.")
        return
    if run("git", "add", "--", rel).returncode != 0:
        print(f"Saved {rel}. Could not stage it for the site.")
        return
    staged = run("git", "diff", "--cached", "--quiet", "--", rel)
    if staged.returncode == 0:
        print("The site already has this update.")
        return
    if staged.returncode != 1:
        print(f"Saved {rel}. Could not check whether it changed.")
        return
    committed = run("git", "commit", "-m", message, "--", rel)
    if committed.returncode != 0:
        print(f"Saved {rel}. The site commit did not finish.")
        return
    ahead = run("git", "rev-list", "--count", "origin/main..HEAD")
    if ahead.returncode != 0 or ahead.stdout.strip() != "1":
        print(f"Saved {rel} in a local commit. Push main to update the site.")
        return
    if run("git", "push", "origin", "HEAD").returncode != 0:
        print(f"Saved {rel}. The push did not finish.")
        return
    print("Pushed. The site updates when that deploy finishes.")


def _event_is_over(message: dict) -> bool:
    meta = message.get("meta") if isinstance(message, dict) else None
    if not isinstance(meta, dict) or meta.get("event_status") != "final":
        return False
    bouts = [bout for bout in (message.get("data") or []) if isinstance(bout, dict)]
    return bool(bouts) and all(bout.get("status") == "final" for bout in bouts)


def _fill_fight(fight: dict, bouts: list[dict]) -> tuple[dict, bool]:
    found = _finished_bout(fight, bouts)
    if found is None:
        return fight, False
    winner, method, rnd = _outcome(found, fight["f1"], fight["f2"])
    if winner is None and method not in {"Draw", "No contest"}:
        return fight, True
    result = {"method": method, "round": rnd}
    if fight.get("winner") == winner and fight.get("result") == result:
        return fight, False
    return {**fight, "winner": winner, "result": result, "status": "final"}, False


def _finished_bout(fight: dict, bouts: list[dict]) -> dict | None:
    for bout in bouts:
        if bout.get("status") != "final":
            continue
        if orient(fight.get("f1") or "", fight.get("f2") or "", *corner_names(bout)) is not None:
            return bout
    return None


def _outcome(bout: dict, f1: str, f2: str) -> tuple[str | None, str | None, int | None]:
    way = orient(f1, f2, *corner_names(bout))
    winner = card_winner(bout, f1, f2, bool(way)) if way is not None else None
    method = _short_method(bout.get("method"))
    if winner is None and SPLIT_RESULT.search(str(bout.get("method") or "")):
        method = "No contest" if "contest" in str(bout.get("method") or "").lower() else "Draw"
    rnd = bout.get("round")
    return winner, method, int(rnd) if isinstance(rnd, int) else None


def _short_method(method: object) -> str | None:
    text = str(method or "").strip()
    if not text:
        return None
    low = text.lower()
    if "no contest" in low:
        return "No contest"
    if "draw" in low:
        return "Draw"
    if low.startswith("decision"):
        if "split" in low:
            return "Split decision"
        if "majority" in low:
            return "Majority decision"
        return "Decision"
    if "ko" in low or "tko" in low:
        return "KO/TKO"
    if "sub" in low:
        return "Submission"
    return text
