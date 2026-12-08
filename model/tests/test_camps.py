"""Gym features: point in time, never the fighter's own fights, namesakes dropped."""

import json
from datetime import date

from bs4 import BeautifulSoup

from octagon.db.parsing import normalize_name
from octagon.features.build import build_feature_rows
from octagon.features.camps import PRIOR_FIGHTS, CampBook, camp_key, load_camps
from octagon.scraping.sherdog import _parse_association
from tests.test_features import canonical, make_bout

GYM = {normalize_name("Alice"): "gym", normalize_name("Erin"): "gym"}


def test_gym_names_compare_without_case_accents_or_punctuation():
    assert camp_key("Serra-Longo Fight Team") == "serra longo fight team"
    assert camp_key("Équipe  Élite!") == "equipe elite"
    assert camp_key("Independent") is None
    assert camp_key(None) is None


def test_association_is_read_from_a_sherdog_profile():
    html = ('<div class="association-class">ASSOCIATION<br/><span itemprop="memberOf">'
            '<a class="association" href="/x"><span itemprop="name"> Topuria Team </span>'
            '</a></span></div>')
    assert _parse_association(BeautifulSoup(html, "lxml")) == "Topuria Team"
    assert _parse_association(BeautifulSoup("<div></div>", "lxml")) is None


def test_a_gym_record_leaves_out_the_fighter_and_the_future():
    book = CampBook(GYM)
    book.record("alice", date(2020, 1, 1), 1.0, 0.5)
    book.record("erin", date(2020, 2, 1), 1.0, 0.5)
    book.record("erin", date(2021, 1, 1), 0.0, 0.5)

    snap = book.snapshot("alice", date(2020, 6, 1))
    assert snap["camp_fights"] == 1.0  # Erin's win only: not Alice's own, not 2021
    assert snap["camp_fighters"] == 1.0
    assert snap["camp_win_pct"] == (1.0 + PRIOR_FIGHTS / 2) / (1 + PRIOR_FIGHTS)
    assert snap["camp_edge"] == 0.5 / (1 + PRIOR_FIGHTS)
    assert book.snapshot("nobody", date(2020, 6, 1))["camp_win_pct"] is None


def test_old_gym_results_age_out():
    book = CampBook(GYM)
    book.record("erin", date(2015, 1, 1), 1.0, 0.5)
    assert book.snapshot("alice", date(2020, 1, 1))["camp_fights"] == 0.0


def test_gym_features_are_point_in_time_by_truncation():
    bouts = [
        make_bout(1, "2020-01-01", "Erin", "Bob"),
        make_bout(2, "2020-06-01", "Alice", "Carol"),
        make_bout(3, "2021-01-01", "Erin", "Dana", winner="fighter2"),
        make_bout(4, "2021-06-01", "Alice", "Frank"),
    ]
    full = build_feature_rows(bouts, {}, camps_by_name=GYM)
    cut = build_feature_rows(bouts[:2], {}, camps_by_name=GYM)
    for key in ("f1_camp_win_pct", "f1_camp_edge", "diff_camp_fights"):
        assert canonical(full, 2)[key] == canonical(cut, 2)[key]
    # By fight 4 Erin's loss counts against Alice's gym.
    assert canonical(full, 4)["f1_camp_win_pct"] < canonical(full, 2)["f1_camp_win_pct"]
    assert canonical(full, 4)["f2_camp_win_pct"] is None


def test_a_namesakes_page_is_not_used(tmp_path):
    cache = tmp_path / "camps.json"
    cache.write_text(json.dumps({
        "alice": {"association": "Gym", "fetched": "2026-01-01",
                  "ufc_fights": [{"date": "2020-01-01", "org": "UFC 1"}]},
        "erin": {"association": "Gym", "fetched": "2026-01-01",
                 "ufc_fights": [{"date": "2011-03-03", "org": "UFC 2"}]},
    }), encoding="utf-8")
    camps = load_camps(cache, {"Alice": {date(2020, 1, 1)}, "Erin": {date(2020, 2, 1)}})
    assert set(camps) == {"alice"}
    book = CampBook(camps)
    assert book.snapshot("alice", date(2026, 1, 1))["camp_fights"] is None
    assert book.snapshot("alice", date(2026, 1, 2))["camp_fights"] == 0
