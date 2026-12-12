"""A finished card's results land on the published picks."""

from octagon.site import apply_card_results, publish_card_results


def _fight(f1, f2, pick):
    return {"f1": f1, "f2": f2, "pick": {"winner": pick}, "winner": None, "result": None}


def _bout(a, b, *, winner, method, rnd=1, status="final"):
    return {
        "status": status,
        "method": method,
        "round": rnd,
        "winner": winner,
        "fighter_a": {"name": a, "winner": winner == a},
        "fighter_b": {"name": b, "winner": winner == b},
    }


def test_a_finished_fight_is_stored_under_the_card_name():
    card = {"event": "UFC Test", "fights": [
        _fight("Beatriz Mesquita", "Marnic Mann", "Marnic Mann"),
    ]}
    updated, waiting = apply_card_results(card, [
        _bout("Bia Mesquita", "Marnic Mann", winner="Bia Mesquita",
              method="Submission", rnd=1),
    ])
    fight = updated["fights"][0]
    assert waiting is False
    assert fight["winner"] == "Beatriz Mesquita"
    assert fight["result"] == {"method": "Submission", "round": 1}
    assert card["fights"][0]["winner"] is None


def test_a_decision_keeps_a_short_method_and_the_round():
    card = {"fights": [_fight("Chris Duncan", "Drew Dober", "Chris Duncan")]}
    updated, _ = apply_card_results(card, [
        _bout("Chris Duncan", "Drew Dober", winner="Chris Duncan",
              method="Decision - Unanimous", rnd=3),
    ])
    assert updated["fights"][0]["result"] == {"method": "Decision", "round": 3}


def test_a_draw_is_a_result_with_no_winner():
    card = {"fights": [_fight("Uros Medic", "Kevin Holland", "Kevin Holland")]}
    updated, waiting = apply_card_results(card, [
        _bout("Uroš Medić", "Kevin Holland", winner=None, method="Draw", rnd=3),
    ])
    fight = updated["fights"][0]
    assert waiting is False
    assert fight["winner"] is None
    assert fight["result"]["method"] == "Draw"


def test_a_live_fight_is_left_blank():
    card = {"fights": [_fight("Ann Alpha", "Bea Bravo", "Ann Alpha")]}
    updated, waiting = apply_card_results(card, [
        _bout("Ann Alpha", "Bea Bravo", winner=None, method=None, status="in_progress"),
    ])
    assert waiting is False
    assert updated["fights"][0]["winner"] is None


def test_a_final_fight_with_no_winner_yet_waits():
    card = {"fights": [_fight("Ann Alpha", "Bea Bravo", "Ann Alpha")]}
    _, waiting = apply_card_results(card, [
        _bout("Ann Alpha", "Bea Bravo", winner=None, method=None),
    ])
    assert waiting is True


def test_another_events_results_do_not_touch_the_card():
    card = {"fights": [_fight("Ann Alpha", "Bea Bravo", "Ann Alpha")]}
    updated, waiting = apply_card_results(card, [
        _bout("Cara Cole", "Dee Diaz", winner="Cara Cole", method="KO/TKO"),
    ])
    assert waiting is False
    assert updated == card


def test_an_unfinished_event_is_not_published(tmp_path, monkeypatch):
    target = tmp_path / "picks.json"
    target.write_text('{"fights": []}\n', encoding="utf-8")
    monkeypatch.setattr("octagon.site.picks_path", lambda: target)
    done = publish_card_results({
        "meta": {"event_status": "in_progress"},
        "data": [_bout("Ann Alpha", "Bea Bravo", winner="Ann Alpha", method="KO/TKO")],
    })
    assert done is False
    assert target.read_text(encoding="utf-8") == '{"fights": []}\n'
