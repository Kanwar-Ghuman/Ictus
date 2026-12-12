"""Gym features: how a fighter's training partners have been doing.

Sherdog records a fighter's gym at scrape time. A dated observation can
support features only after that date. A gym's record uses earlier bouts
of known teammates and excludes the fighter's own fights.
"""

from __future__ import annotations

import bisect
import json
import re
import unicodedata
from dataclasses import dataclass
from datetime import date
from pathlib import Path

# A gym's form is judged on its members' UFC fights in this window.
CAMP_WINDOW_DAYS = 3 * 365
# Pretend each gym also has this many .500 fights, so a two-fight gym
# can't look perfect or hopeless.
PRIOR_FIGHTS = 10.0
# Sherdog's placeholders for "no gym".
_NO_GYM = {"independent", "none", "n a", "unknown", "unaffiliated"}


def camp_key(association: str | None) -> str | None:
    """A comparable form of a gym name: no accents, case or punctuation."""
    if not association:
        return None
    folded = unicodedata.normalize("NFKD", association)
    folded = "".join(c for c in folded if not unicodedata.combining(c)).lower()
    key = " ".join(re.sub(r"[^a-z0-9]+", " ", folded).split())
    return None if not key or key in _NO_GYM else key


@dataclass(frozen=True)
class ObservedCamp:
    gym: str
    observed: date


def load_camps(path: Path, ufc_dates: dict[str, set[date]] | None = None) -> dict[str, ObservedCamp]:
    """{normalize_name(fighter): dated membership} from the fetch-camps cache.

    A cached page that lists none of the fighter's known UFC fights belongs
    to a namesake and is dropped, the same check the regional records use.
    """
    from octagon.db.parsing import normalize_name
    from octagon.db.regional import _is_same_person

    if not path.exists():
        return {}
    cache = json.loads(path.read_text(encoding="utf-8"))
    known = {normalize_name(name): days for name, days in (ufc_dates or {}).items()}
    camps = {}
    for key, record in cache.items():
        camp = camp_key(record.get("association"))
        if camp is None:
            continue
        page = {"fetched": record.get("fetched"), "regional_fights": record.get("ufc_fights", [])}
        try:
            observed = date.fromisoformat(str(record.get("fetched") or "")[:10])
        except ValueError:
            continue
        key = normalize_name(key)
        if _is_same_person(page, known.get(key, set())):
            camps[key] = ObservedCamp(camp, observed)
    return camps


class CampBook:
    """Every gym's UFC results so far, in fight order, for point-in-time lookups."""

    def __init__(self, camps: dict[str, ObservedCamp | str] | None):
        self.camps = camps or {}
        # gym -> parallel lists of (day ordinal, fighter key, score, Elo-expected score)
        self._days: dict[str, list[int]] = {}
        self._fighters: dict[str, list[str]] = {}
        self._scores: dict[str, list[float]] = {}
        self._expected: dict[str, list[float]] = {}

    def _camp_on(self, fighter_key: str, on_date: date) -> str | None:
        membership = self.camps.get(fighter_key)
        if isinstance(membership, ObservedCamp):
            return membership.gym if membership.observed < on_date else None
        return membership

    def snapshot(self, fighter_key: str, on_date: date) -> dict[str, float | None]:
        """The gym's record before on_date, leaving out this fighter's own fights.

        camp_edge is how much better the gym's fighters did than their Elo
        ratings said they would: a gym effect on top of each fighter's skill.
        """
        camp = self._camp_on(fighter_key, on_date)
        if camp is None:
            return {"camp_win_pct": None, "camp_edge": None,
                    "camp_fights": None, "camp_fighters": None}
        days = self._days.get(camp, [])
        start = bisect.bisect_left(days, on_date.toordinal() - CAMP_WINDOW_DAYS)
        end = bisect.bisect_left(days, on_date.toordinal())
        fighters = self._fighters.get(camp, [])
        scores = self._scores.get(camp, [])
        expected = self._expected.get(camp, [])
        others = [i for i in range(start, end) if fighters[i] != fighter_key]
        won = sum(scores[i] for i in others)
        beat = sum(scores[i] - expected[i] for i in others)
        return {
            "camp_win_pct": (won + PRIOR_FIGHTS / 2) / (len(others) + PRIOR_FIGHTS),
            "camp_edge": beat / (len(others) + PRIOR_FIGHTS),
            "camp_fights": float(len(others)),
            "camp_fighters": float(len({fighters[i] for i in others})),
        }

    def record(self, fighter_key: str, on_date: date, score: float, expected: float) -> None:
        """Add one finished UFC fight: score 1 win, 0 loss, 0.5 draw, and the
        score the fighter's Elo expected beforehand. Call in date order."""
        camp = self._camp_on(fighter_key, on_date)
        if camp is None:
            return
        self._days.setdefault(camp, []).append(on_date.toordinal())
        self._fighters.setdefault(camp, []).append(fighter_key)
        self._scores.setdefault(camp, []).append(score)
        self._expected.setdefault(camp, []).append(expected)
