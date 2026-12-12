from octagon.card_cache import cache_key, load_or_fit


def test_history_cache_reuses_fits_and_invalidates_on_corrections(tmp_path):
    path = tmp_path / "cache"
    calls = []

    def fit():
        calls.append(1)
        return {"fit": len(calls)}

    original = cache_key(("2026-12-05", 2.0))
    corrected = cache_key(("2026-12-05", 1.8))
    assert load_or_fit(path, original, fit) == {"fit": 1}
    assert load_or_fit(path, original, fit) == {"fit": 1}
    assert load_or_fit(path, corrected, fit) == {"fit": 2}
