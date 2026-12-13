"""Deterministic execution safety tests; all exchange activity uses a fake client."""

import copy
import threading
import time
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D

import pytest
from fastapi.testclient import TestClient

from octagon.trading.engine import TradingEngine, rest_quotes
from octagon.trading.kalshi import KalshiTransportError
from octagon.trading.ledger import Ledger
from octagon.trading.risk import (
    RiskPolicy, bout_allowance, money, required_edge, size_candidate,
)
from octagon.trading.service import Recorder, create_app, local_gateway, process_lease
from octagon.trading.signal import moneyline_probability, pure_stack


def iso(seconds=0):
    return (datetime.now(timezone.utc) + timedelta(seconds=seconds)).isoformat()


def card():
    return {"slug": "test_card", "event": "UFC Test", "date": iso()[:10], "bouts": [
        {"f1": "Alpha Fighter", "f2": "Bravo Fighter", "p_skill": 0.8, "p_market": 0.8,
         "f1_ufc_fights": 8, "f2_ufc_fights": 8},
        {"f1": "Charlie Fighter", "f2": "Delta Fighter", "p_skill": 0.8, "p_market": 0.8,
         "f1_ufc_fights": 8, "f2_ufc_fights": 8},
    ]}


def request(two=False):
    mappings = []
    for index, bout in enumerate(card()["bouts"][:2 if two else 1]):
        mappings.append({"bout_id": str(index + 1), "ticker": f"WIN-{index}",
                         "f1": bout["f1"], "f2": bout["f2"],
                         "yes_fighter": bout["f1"], "confirmed": True})
    return {"card_slug": "test_card", "espn_event_id": "event-1",
            "budget_dollars": "200.00", "mappings": mappings}


def feed():
    return {"success": True, "data": [
        {"bout_id": str(i + 1), "status": "scheduled", "round": None,
         "winner": None, "method": None,
         "fighter_a": {"name": b["f1"], "winner": False},
         "fighter_b": {"name": b["f2"], "winner": False}}
        for i, b in enumerate(card()["bouts"])
    ], "meta": {"event_id": "event-1", "event_name": "UFC Test", "event_status": "in_progress",
                "captured_at": iso(), "espn_updated_at": iso(), "seq": 1}}


class Exchange:
    environment = "demo"

    def __init__(self):
        self.orders = {}
        self.fills = {}
        self.sent = []
        self.raise_on_submit = None
        self.hide_orders = False
        self.positions = []
        self.status = "active"
        self.fee_type = "quadratic"
        self.partial_count = None
        self.resting = []
        self.canceled = []

    def get_market(self, ticker):
        index = int(ticker.split("-")[-1])
        return {"ticker": ticker, "market_type": "binary", "yes_sub_title": card()["bouts"][index]["f1"],
                "event_ticker": "KXUFCFIGHT-EVENT", "rules_primary": (
                    f'Winner of {card()["bouts"][index]["f1"]} vs {card()["bouts"][index]["f2"]}.'
                ), "occurrence_datetime": iso(3600),
                "status": self.status, "open_time": iso(-3600), "close_time": iso(3600),
                "notional_value_dollars": "1.0000", "exchange_index": 0}

    def get_event(self, ticker):
        return {"series_ticker": "KXUFCFIGHT"}

    def get_series(self, ticker):
        return {"fee_type": self.fee_type, "fee_multiplier": 1}

    def get_exchange_status(self):
        return {"trading_active": True}

    def get_orderbook(self, ticker):
        return {"orderbook_fp": {"yes_dollars": [["0.4900", "100.00"]],
                                 "no_dollars": [["0.5000", "100.00"]]}}

    def get_balance(self):
        return {"balance": 100000}

    def list_orders(self, **kwargs):
        return []

    def list_positions(self, **kwargs):
        return self.positions

    def create_ioc_order(self, ticker, side, price, count, client_order_id):
        self.sent.append(client_order_id)
        if self.raise_on_submit:
            raise self.raise_on_submit
        quantity = self.partial_count if self.partial_count is not None else D(count)
        self.orders[client_order_id] = {
            "order_id": client_order_id, "client_order_id": client_order_id,
            "ticker": ticker, "outcome_side": side, "book_side": "bid" if side == "yes" else "ask",
            "status": "executed" if quantity == count else "canceled",
            "fill_count_fp": str(quantity), "remaining_count_fp": "0.00",
            "initial_count_fp": str(count),
        }
        self.fills[client_order_id] = [] if quantity == 0 else [{
            "fill_id": "fill-" + client_order_id, "order_id": client_order_id, "ticker": ticker,
            "outcome_side": side, "book_side": "bid" if side == "yes" else "ask",
            "count_fp": str(quantity), "yes_price_dollars": str(price if side == "yes" else 1 - price),
            "fee_cost": "0.01",
        }]
        self.positions.append({"ticker": ticker, "position_fp": str(quantity if side == "yes" else -quantity)})
        return {"order_id": client_order_id, "client_order_id": client_order_id}

    def create_resting_order(self, ticker, side, price, count, client_order_id, expiration_time):
        self.resting.append((client_order_id, price, count, expiration_time))
        self.orders[client_order_id] = {
            "order_id": client_order_id, "client_order_id": client_order_id,
            "ticker": ticker, "outcome_side": side, "book_side": "bid" if side == "yes" else "ask",
            "status": "resting", "fill_count_fp": "0.00", "remaining_count_fp": f"{count}.00",
            "initial_count_fp": str(count),
        }
        self.fills[client_order_id] = []
        return {"order_id": client_order_id, "client_order_id": client_order_id}

    def cancel_order(self, order_id, *, ticker):
        self.canceled.append(order_id)
        # A pulled bid keeps showing what was left; the engine must still book it.
        self.orders[order_id]["status"] = "canceled"
        return {"order_id": order_id, "reduced_by": self.orders[order_id]["remaining_count_fp"]}

    def get_order(self, order_id):
        return self.orders[order_id]

    def find_order_by_client_id(self, client_id, **kwargs):
        return None if self.hide_orders else self.orders.get(client_id)

    def list_fills(self, order_id):
        return self.fills[order_id]


@pytest.fixture
def setup(tmp_path):
    exchange = Exchange()
    engine = TradingEngine(Ledger(tmp_path / "ledger.db"), exchange)
    engine.configure(request(), card())
    engine.update_feed(feed())
    return engine, exchange


def candidate(**overrides):
    args = dict(side="yes", probability=D("0.8"), price=D("0.5"), depth=D(100),
                spread=D("0.01"), allowance=D(10), fee_multiplier=D(1), policy=RiskPolicy())
    args.update(overrides)
    return size_candidate(**args)


@pytest.mark.parametrize("amount", ["nan", "Infinity", "-1", "1.001", True, "invalid"])
def test_budget_is_finite_exact_nonnegative(amount):
    with pytest.raises(ValueError):
        money(amount)


def test_sizing_never_forces_spend_or_exceeds_displayed_depth():
    assert candidate(probability=D("0.54")) is None
    assert candidate(allowance=D("0.01")) is None
    assert candidate(spread=D("0.2")) is None
    assert candidate(depth=D("0.99")) is None
    result = candidate(depth=D("3.9"))
    assert result.count == 3
    assert result.estimated_cost <= result.reserved_cost <= D("10")


def test_paper_fills_once_and_never_calls_exchange_order(setup):
    engine, exchange = setup
    engine.start()
    engine.tick()
    engine.update_feed(feed())
    engine.tick()
    status = engine.status()
    assert not exchange.sent
    assert len(status["orders"]) == 1
    assert status["orders"][0]["status"] == "paper_filled"
    # One fight, huge edge: capped at 40% of the $200 budget and by displayed depth.
    assert D(status["event"]["spent_dollars"]) <= D("80")
    assert D(status["event"]["reserved_dollars"]) == 0
    assert status["readiness"]["live_enabled"] is False


@pytest.mark.parametrize("change", [
    lambda f: f["meta"].update(espn_updated_at=None),
    lambda f: f["meta"].update(espn_updated_at=iso(-100)),
    lambda f: f["meta"].update(captured_at=iso(-100)),
    lambda f: f["meta"].update(espn_updated_at=iso(100)),
    lambda f: f["meta"].update(event_id="wrong"),
    lambda f: f["meta"].update(event_status="final"),
    lambda f: f.update(success=False, data=None),
    lambda f: f["data"][0].update(status="in_progress"),
    lambda f: f["data"][0].update(status="final"),
    lambda f: f["data"][0].update(status="unknown"),
    lambda f: f["data"][0].update(round=1),
    lambda f: f["data"][0]["fighter_a"].update(name="Someone Else"),
    lambda f: f["data"].append(copy.deepcopy(f["data"][0])),
])
def test_ineligible_feed_never_spends(setup, change):
    engine, exchange = setup
    message = feed()
    change(message)
    engine.update_feed(message)
    engine.start()
    engine.tick()
    assert engine.status()["orders"] == []
    assert engine.status()["decisions"][0]["action"] == "skip"


def test_started_bout_cannot_be_reopened_by_later_scheduled_packet(setup):
    engine, _ = setup
    message = feed()
    message["data"][0]["status"] = "in_progress"
    engine.update_feed(message)
    engine.update_feed(feed())
    engine.start()
    engine.tick()
    assert not engine.status()["orders"]
    recovered = TradingEngine(engine.ledger, Exchange())
    recovered.update_feed(feed())
    recovered.start()
    recovered.tick()
    assert not recovered.status()["orders"]


def test_disconnection_and_stop_during_quote_block_dispatch(setup):
    engine, exchange = setup
    original = exchange.get_orderbook

    def slow_quote(ticker):
        engine.stop()
        return original(ticker)

    exchange.get_orderbook = slow_quote
    engine.start()
    engine.tick()
    assert not engine.status()["orders"]
    engine.disconnect_feed()
    assert engine.status()["feed_connected"] is False


@pytest.mark.parametrize("field,value", [("status", "closed"), ("fee_type", "flat")])
def test_unavailable_market_or_unknown_fees_block(setup, field, value):
    engine, exchange = setup
    setattr(exchange, field, value)
    engine.start()
    engine.tick()
    assert not engine.status()["orders"]


def demo_engine(tmp_path, exchange=None):
    exchange = exchange or Exchange()
    engine = TradingEngine(Ledger(tmp_path / "demo.db"), exchange, mode="demo")
    engine.sleep = lambda seconds: None
    engine.configure(request(), card())
    engine.update_feed(feed())
    return engine, exchange


def test_fractional_demo_fill_releases_only_verified_unused_reservation(tmp_path):
    exchange = Exchange()
    exchange.partial_count = D("2.50")
    engine, _ = demo_engine(tmp_path, exchange)
    engine.start()
    engine.tick()
    order = engine.status()["orders"][0]
    assert order["filled_count"] == "2.50"
    assert D(order["cost_dollars"]) == D("1.26")
    assert order["status"] == "demo_filled"
    engine.stop()
    engine.start()  # Own reconciled positions are allowed after a restart.


def test_settled_prior_bout_does_not_block_remaining_bout(tmp_path):
    engine, exchange = demo_engine(tmp_path)
    engine.configure(request(two=True), card())
    first_feed = feed()
    first_feed["data"] = first_feed["data"][:1]
    engine.update_feed(first_feed)
    engine.start()
    engine.tick()
    engine.stop()
    assert len(exchange.sent) == 1
    exchange.positions = []  # First bout has settled at the exchange.
    engine.update_feed(feed())
    engine.start()
    engine.tick()
    assert len(exchange.sent) == 2


def test_slow_start_cannot_override_later_stop(tmp_path):
    engine, exchange = demo_engine(tmp_path)
    entered, released = threading.Event(), threading.Event()

    def slow_balance():
        entered.set()
        assert released.wait(3)
        return {"balance": 100000}

    exchange.get_balance = slow_balance
    with ThreadPoolExecutor(max_workers=1) as pool:
        started = pool.submit(engine.start)
        assert entered.wait(3)
        assert engine.stop()["running"] is False
        released.set()
        with pytest.raises(ValueError, match="canceled by Stop"):
            started.result(timeout=3)
    assert not engine.running.is_set()


def test_start_requires_reviewed_configuration_and_current_process(setup):
    engine, exchange = setup
    auth = {"Authorization": "Bearer " + "a" * 48}
    api = TestClient(create_app(engine, "a" * 48))
    old = engine.status()
    reviewed = {"session_id": old["event"]["session_id"], "config_version": old["config_version"]}
    assert api.post("/api/trading/start", headers=auth, json={}).status_code == 422
    changed = request()
    changed["budget_dollars"] = "500.00"
    engine.configure(changed, card())
    assert api.post("/api/trading/start", headers=auth, json=reviewed).status_code == 400
    assert not engine.running.is_set()
    recovered = TradingEngine(engine.ledger, exchange)
    assert recovered.config_version() != engine.config_version()
    with pytest.raises(ValueError, match="changed"):
        recovered.start(session_id=engine.session_id, config_version=engine.config_version())


def test_stop_invalidates_start_requests_that_arrive_late(setup):
    engine, _ = setup
    auth = {"Authorization": "Bearer " + "a" * 48}
    api = TestClient(create_app(engine, "a" * 48))
    start_body = {"session_id": engine.session_id, "config_version": engine.config_version()}
    assert api.post("/api/trading/stop", headers=auth, json={}).status_code == 200
    assert api.post("/api/trading/start", headers=auth, json=start_body).status_code == 400
    assert not engine.running.is_set()


def test_wrong_opponent_or_wrong_market_date_is_not_eligible(setup):
    engine, exchange = setup
    original = exchange.get_market

    def other_opponent(ticker):
        return original(ticker) | {"rules_primary": "Alpha Fighter vs Someone Else"}

    exchange.get_market = other_opponent
    with pytest.raises(ValueError, match="name both fighters"):
        engine.configure(request(), card())

    def old_event(ticker):
        return original(ticker) | {"occurrence_datetime": iso(-10 * 86400)}

    exchange.get_market = old_event
    engine.start()
    engine.tick()
    assert not engine.status()["orders"]
    assert "occurrence date" in engine.status()["decisions"][0]["reason"]


def test_unknown_manual_demo_position_blocks_unattempted_market(tmp_path):
    engine, exchange = demo_engine(tmp_path)
    exchange.positions = [{"ticker": "WIN-0", "position_fp": "1.00"}]
    with pytest.raises(ValueError, match="holdings differ"):
        engine.start()


def test_no_purchase_uses_no_liability_and_preserves_direction(tmp_path):
    engine, exchange = demo_engine(tmp_path)
    changed = card()
    changed["bouts"][0]["p_skill"] = 0.2
    changed["bouts"][0]["p_market"] = 0.2
    engine.configure(request(), changed)
    engine.start()
    engine.tick()
    order = engine.status()["orders"][0]
    assert order["side"] == "no"
    assert order["status"] == "demo_filled"
    assert D(order["cost_dollars"]) == D(order["count"]) * D("0.51") + D("0.01")
    assert exchange.fills[order["id"]][0]["yes_price_dollars"] == "0.4900"


def test_timeout_keeps_reservation_across_restart_and_never_retries(tmp_path):
    engine, exchange = demo_engine(tmp_path)
    exchange.raise_on_submit = KalshiTransportError("timeout", ambiguous=True)
    engine.start()
    engine.tick()
    engine.tick()
    assert engine.running.is_set()
    assert D(engine.status()["event"]["reserved_dollars"]) > 0
    assert len(exchange.sent) == 1
    engine.stop()
    engine.reconcile()
    assert D(engine.status()["event"]["reserved_dollars"]) > 0
    recovered = TradingEngine(engine.ledger, exchange, mode="demo")
    with pytest.raises(ValueError, match="Unresolved"):
        recovered.start()
    recovered.tick()
    assert len(exchange.sent) == 1


def test_a_failed_fill_read_does_not_stop_the_session(tmp_path):
    engine, exchange = demo_engine(tmp_path)
    engine.sleep = lambda seconds: None

    def unread(order_id):
        raise KalshiTransportError("read failed", status_code=503, ambiguous=False)

    exchange.get_order = unread
    engine.start()
    engine.tick()
    engine.tick()
    assert engine.running.is_set()
    assert D(engine.status()["event"]["reserved_dollars"]) > 0
    assert len(exchange.sent) == 1


def test_lagging_fill_clears_on_the_next_pass_without_a_resume(tmp_path):
    engine, exchange = demo_engine(tmp_path)
    engine.sleep = lambda seconds: None
    real_fills, calls = exchange.list_fills, []

    def lagging(order_id):
        calls.append(order_id)
        return [] if len(calls) < 5 else real_fills(order_id)

    exchange.list_fills = lagging
    engine.start()
    engine.tick()
    assert engine.running.is_set()
    assert D(engine.status()["event"]["reserved_dollars"]) > 0
    assert len(exchange.sent) == 1
    engine.tick()
    assert engine.running.is_set()
    assert engine.status()["orders"][0]["status"] == "demo_filled"
    assert D(engine.status()["event"]["reserved_dollars"]) == 0
    assert len(exchange.sent) == 1


def test_definitive_rejection_releases_but_read_error_after_ack_does_not(tmp_path):
    engine, exchange = demo_engine(tmp_path)
    exchange.raise_on_submit = KalshiTransportError("forbidden", status_code=403, ambiguous=False)
    engine.start()
    engine.tick()
    assert engine.status()["orders"][0]["status"] == "rejected"
    assert D(engine.status()["event"]["reserved_dollars"]) == 0
    engine2, exchange2 = demo_engine(tmp_path / "second")

    def failed_read(order_id):
        raise KalshiTransportError("read failed", status_code=403, ambiguous=False)

    exchange2.get_order = failed_read
    engine2.start()
    engine2.tick()
    assert engine2.status()["orders"][0]["status"] == "unknown"
    assert D(engine2.status()["event"]["reserved_dollars"]) > 0


@pytest.mark.parametrize("mutation", ["missing", "duplicate", "wrong_side", "over_limit"])
def test_incomplete_or_invalid_fills_never_release_reservation(tmp_path, mutation):
    engine, exchange = demo_engine(tmp_path)
    original = exchange.list_fills

    def changed(order_id):
        rows = copy.deepcopy(original(order_id))
        if mutation == "missing":
            return []
        if mutation == "duplicate":
            return rows + rows
        if mutation == "wrong_side":
            rows[0]["outcome_side"] = "no"
        if mutation == "over_limit":
            rows[0]["fee_cost"] = "100000.00"
        return rows

    exchange.list_fills = changed
    engine.start()
    engine.tick()
    assert D(engine.status()["event"]["reserved_dollars"]) > 0
    # A late fill record is retried on the next pass. A bad record stops the bot.
    assert engine.running.is_set() is (mutation == "missing")


def test_journal_prevents_budget_reset_and_recovers_last_selected_event(setup):
    engine, _ = setup
    engine.start()
    engine.tick()
    engine.stop()
    smaller = request()
    smaller["budget_dollars"] = "0.01"
    with pytest.raises(ValueError, match="below spent"):
        engine.configure(smaller, card())
    other = request()
    other["espn_event_id"] = "event-2"
    engine.configure(other, card())
    engine.configure(request(), card())
    recovered = TradingEngine(engine.ledger, Exchange())
    assert recovered.status()["event"]["event_id"] == "event-1"
    assert D(recovered.status()["event"]["spent_dollars"]) > 0
    assert recovered.running.is_set() is False


def test_unfunded_card_switch_updates_persisted_slug(setup):
    engine, _ = setup
    changed_card, changed_request = card(), request()
    changed_card["slug"] = changed_request["card_slug"] = "updated_card"
    engine.configure(changed_request, changed_card)
    assert engine.status()["event"]["card_slug"] == "updated_card"


def test_concurrent_ledger_reservations_cannot_double_spend(setup):
    engine, _ = setup

    def reserve(i):
        try:
            return engine.ledger.reserve(engine.session_id, str(i), f"T-{i}", candidate())
        except ValueError:
            return None

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(reserve, range(8)))
    assert sum(result is not None for result in results) == 1
    assert D(engine.status()["event"]["reserved_dollars"]) <= D(200)


def test_service_requires_auth_and_rejects_other_origins(setup):
    engine, _ = setup
    token = "a" * 48
    api = TestClient(create_app(engine, token))
    assert api.get("/api/trading/status").status_code == 401
    auth = {"Authorization": "Bearer " + token}
    assert api.get("/api/trading/status", headers=auth).status_code == 200
    assert api.post("/api/trading/start", headers=auth | {"Origin": "https://evil.example"}).status_code == 403
    response = api.post("/api/trading/configure", json=request() | {"mode": "live"}, headers=auth)
    assert response.status_code == 422
    assert api.get("/api/trading/status", headers=auth | {"Host": "evil.example"}).status_code == 400


@pytest.mark.parametrize("url", ["ws://example.com/ws", "http://127.0.0.1/ws",
                                 "ws://127.0.0.1/ws?token=secret", "ws://user@localhost/ws"])
def test_gateway_is_loopback_only(url):
    with pytest.raises(ValueError):
        local_gateway(url)


def test_live_mode_requires_live_enabled_production_client_and_cap(tmp_path):
    ledger = Ledger(tmp_path / "ledger.db")
    with pytest.raises(ValueError, match="live-enabled production client"):
        TradingEngine(ledger, Exchange(), mode="live", max_budget=D("5"))
    exchange = Exchange()
    exchange.environment = "production"
    with pytest.raises(ValueError, match="live-enabled production client"):
        TradingEngine(ledger, exchange, mode="live", max_budget=D("5"))
    exchange.live_enabled = True
    with pytest.raises(ValueError, match="hard maximum event budget"):
        TradingEngine(ledger, exchange, mode="live")
    with pytest.raises(ValueError, match="Mode must be"):
        TradingEngine(ledger, exchange, mode="production", max_budget=D("5"))


def test_live_mode_enforces_hard_cap_and_submits_through_exchange(tmp_path):
    exchange = Exchange()
    exchange.environment, exchange.live_enabled = "production", True
    loose = RiskPolicy(max_bout_fraction=D("1"))
    engine = TradingEngine(Ledger(tmp_path / "live.db"), exchange, mode="live", max_budget=D("5"),
                           policy=loose)
    engine.sleep = lambda seconds: None
    over = request()
    over["budget_dollars"] = "5.01"
    with pytest.raises(ValueError, match="hard cap"):
        engine.configure(over, card())
    capped = request()
    capped["budget_dollars"] = "5.00"
    engine.configure(capped, card())
    engine.update_feed(feed())
    engine.start()
    engine.tick()
    status = engine.status()
    assert status["readiness"]["live_enabled"] is True
    assert status["max_budget_dollars"] == "5"
    assert exchange.sent
    assert status["decisions"][-1]["action"] == "live"
    assert status["orders"][0]["status"] == "filled" and engine.running.is_set()
    assert D(status["event"]["spent_dollars"]) + D(status["event"]["reserved_dollars"]) <= D("5")


def test_cli_live_mode_requires_confirmation_and_cap(monkeypatch):
    from octagon.trading import __main__ as cli

    calls = []
    monkeypatch.setattr(cli, "run", lambda *a, **k: calls.append((a, k)))
    monkeypatch.setattr(cli, "load_dotenv", lambda: None)
    with pytest.raises(SystemExit):
        cli.main(["--mode", "live", "--max-event-dollars", "5"])
    with pytest.raises(SystemExit):
        cli.main(["--mode", "live", "--confirm-real-money"])
    with pytest.raises(SystemExit):
        cli.main(["--mode", "live", "--confirm-real-money", "--max-event-dollars", "5",
                  "--max-bout-fraction", "1.5"])
    assert not calls
    cli.main(["--mode", "live", "--confirm-real-money", "--max-event-dollars", "5",
              "--max-bout-fraction", "1", "--min-edge", "0.02", "--inplay-reserve", "0.5",
              "--min-ufc-fights", "0", "--max-source-age-seconds", "180"])
    (args, kwargs), = calls
    assert args[0] == "live" and args[4] == "production"
    assert kwargs["max_event_dollars"] == D("5")
    policy = kwargs["policy"]
    assert policy.max_bout_fraction == D("1") and policy.min_net_edge == D("0.02")
    assert policy.inplay_reserve == D("0.5") and policy.min_ufc_fights == 0
    assert kwargs["policy"].max_source_age_seconds == 180


def test_process_lease_and_record_rotation(tmp_path):
    with process_lease(tmp_path):
        with pytest.raises(ValueError, match="already owns"):
            with process_lease(tmp_path):
                pass
    record = Recorder(tmp_path, max_bytes=100)
    for i in range(10):
        record("test", {"index": i})
    assert len(list(tmp_path.glob("observations.jsonl*"))) <= 8  # the live file and seven older
    for i in range(10):
        record("market_feed", {"index": i})
    # The raw price stream rotates on its own and never pushes decisions out.
    assert len(list(tmp_path.glob("market_feed.jsonl*"))) <= 4
    assert len(list(tmp_path.glob("observations.jsonl*"))) <= 8
    assert "market_feed" not in "".join(p.read_text() for p in tmp_path.glob("observations.jsonl*"))


def test_rest_book_does_not_accept_cents_or_nan_as_dollars():
    with pytest.raises(ValueError):
        rest_quotes({"orderbook": {"yes": [[49, 100]], "no": [[50, 100]]}})
    with pytest.raises(ValueError):
        rest_quotes({"orderbook_fp": {"yes_dollars": [["NaN", "1"]],
                                     "no_dollars": [["0.5", "1"]]}})


def test_lagging_fill_records_are_rechecked_without_pausing(tmp_path):
    exchange = Exchange()
    engine, _ = demo_engine(tmp_path, exchange)
    real_fills, calls = exchange.list_fills, []

    def lagging(order_id):
        calls.append(order_id)
        return [] if len(calls) == 1 else real_fills(order_id)

    exchange.list_fills = lagging
    engine.start()
    engine.tick()
    assert len(calls) == 2 and len(exchange.sent) == 1
    assert engine.running.is_set()
    order = engine.status()["orders"][0]
    assert order["status"] == "demo_filled" and D(engine.status()["event"]["reserved_dollars"]) == 0


def test_quiet_but_connected_market_stream_is_not_stale(setup):
    engine, exchange = setup
    engine.market_stream_required = True
    engine.update_book({"type": "orderbook_snapshot", "sid": 1, "seq": 1, "msg": {
        "market_ticker": "WIN-0", "yes_dollars_fp": [["0.4900", "100.00"]],
        "no_dollars_fp": [["0.5000", "100.00"]]}})
    assert engine.book.last_updated("WIN-0") is not None
    with engine.book_lock:
        engine.book._books["WIN-0"].received_at -= 60  # no deltas for a minute
    engine.start()
    engine.tick()
    assert engine.status()["market_connected"] is True
    assert all("websocket" not in d["reason"] for d in engine.status()["decisions"])
    engine.disconnect_book()
    assert engine.status()["market_connected"] is False


def test_dropped_market_stream_still_trades_the_fresh_quote(setup):
    engine, _exchange = setup
    engine.market_stream_required = True
    engine.disconnect_book()
    engine.start()
    engine.tick()
    assert engine.status()["orders"]
    assert all("websocket" not in d["reason"] for d in engine.status()["decisions"])


def _seed_fill(engine, *, side, price, count=6):
    with engine.ledger.connection() as db:
        db.execute(
            "INSERT INTO orders(id,session_id,bout_id,ticker,side,count,price,reserved,spent,status,filled_count) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            ("seed", engine.session_id, "1:r1", "WIN-0", side, count, price, 0, 100000,
             "paper_filled", str(count)),
        )


def test_high_odds_position_is_not_flipped(setup):
    engine, _exchange = setup
    _seed_fill(engine, side="no", price="0.2400")
    engine.start()
    engine.tick()
    assert [o for o in engine.status()["orders"] if o["side"] == "yes"] == []
    assert any("Sticking with Bravo Fighter" in d["reason"] for d in engine.status()["decisions"])


def test_high_odds_position_can_still_be_added_to(setup):
    engine, _exchange = setup
    _seed_fill(engine, side="yes", price="0.2400")
    engine.start()
    engine.tick()
    added = [o for o in engine.status()["orders"] if o["id"] != "seed"]
    assert added and all(o["side"] == "yes" for o in added)


def test_oct31_brown_smith_edge_now_trades():
    # Model 38% vs a 29¢ ask: ~7¢ edge after fees. The old 5pt haircut + 4pt bar skipped it.
    result = candidate(probability=D("0.3795"), price=D("0.29"), allowance=D("1.00"))
    assert result is not None and result.count == 3
    assert result.net_edge >= RiskPolicy().min_net_edge


def test_a_fight_gets_its_slice_but_never_more_than_half_its_kelly_stake():
    policy = RiskPolicy()
    common = dict(budget=D(12), remaining=D(12), phase_available=D(12), phase_pool=D(12),
                  open_bouts=12, phase_bout_spent=D(0), bout_spent=D(0), policy=policy)
    # A $1 slice each. Half of Kelly is what binds on ordinary edges.
    assert bout_allowance(kelly=D("0.10"), **common) == D("0.6")   # 12 x 10% x one half
    assert bout_allowance(kelly=D("0.05"), **common) == D("0.3")
    assert bout_allowance(kelly=D("0.90"), **common) == D(2)       # a huge edge: two slices at most
    # Late in the night the slices grow, but a thin edge still gets a thin stake.
    late = common | dict(open_bouts=2)
    assert bout_allowance(kelly=D("0.05"), **late) == D("0.3")
    assert bout_allowance(kelly=D("0.90"), **late) == D(3)         # the 25% per-fight ceiling
    assert bout_allowance(kelly=D("0.90"), **late | dict(phase_bout_spent=D(3), bout_spent=D(3))) == 0
    # Money already on the fight in another phase counts against the same stake.
    assert bout_allowance(kelly=D("0.10"), **common | dict(bout_spent=D("0.4"))) == D("0.2")


def test_small_budget_long_card_still_buys_one_contract():
    # Oct 31 numbers: $5 budget, in-fight reserve, 12 fights -> 29¢ slice < 31¢ contract.
    policy = RiskPolicy()
    room = dict(budget=D(5), remaining=D(5), phase_available=D("3.5"), phase_pool=D("3.5"),
                open_bouts=12, phase_bout_spent=D(0), bout_spent=D(0), policy=policy)
    allowance = bout_allowance(kelly=D("0.10"), unit_cost=D("0.31"), **room)
    assert allowance == D("0.31")
    assert candidate(probability=D("0.3795"), price=D("0.29"), allowance=allowance).count == 1
    # ...but only once per fight per phase, and never past the hard limits.
    assert bout_allowance(kelly=D("0.10"), unit_cost=D("0.31"),
                          **room | dict(phase_bout_spent=D("0.31"))) == 0
    assert bout_allowance(kelly=D("0.10"), unit_cost=D("0.31"),
                          **room | dict(phase_available=D("0.20"))) == D("0.20")


def test_budget_is_shared_across_the_card_not_first_come(tmp_path):
    exchange = Exchange()
    engine = TradingEngine(Ledger(tmp_path / "card.db"), exchange)
    engine.configure(request(two=True), card())
    engine.update_feed(feed())
    engine.start()
    engine.tick()
    orders = engine.status()["orders"]
    assert {o["bout_id"] for o in orders} == {"1", "2"}
    # Two strong edges each get up to two half-budget slices, capped at 40% each.
    assert all(D(o["cost_dollars"]) <= D("80") for o in orders)


def test_missed_order_is_retried_after_cooldown(tmp_path):
    exchange = Exchange()
    exchange.environment, exchange.live_enabled = "production", True
    engine = TradingEngine(Ledger(tmp_path / "retry.db"), exchange, mode="live",
                           max_budget=D("200"))
    engine.sleep = lambda seconds: None
    engine.configure(request(), card())
    engine.update_feed(feed())
    engine.start()
    exchange.partial_count = D(0)          # IOC misses: price moved away
    engine.tick()
    assert engine.status()["orders"][0]["status"] == "unfilled"
    engine.update_feed(feed())
    engine.tick()                          # inside the cooldown: no new attempt
    assert len(engine.status()["orders"]) == 1
    assert "Waiting" in engine.status()["decisions"][0]["reason"]
    engine.last_attempt["1"] -= RiskPolicy().prefight_retry_seconds
    exchange.partial_count = None
    engine.update_feed(feed())
    engine.tick()
    orders = engine.status()["orders"]
    assert [o["bout_id"] for o in orders] == ["1:p2", "1"]
    assert orders[0]["status"] == "filled"
    assert len(exchange.sent) == 2


def test_retries_are_bounded(setup):
    engine, _ = setup
    policy = engine.policy
    engine.start()
    for _ in range(policy.max_prefight_attempts + 2):
        engine.last_attempt.clear()
        engine.update_feed(feed())
        engine.tick()
    assert len(engine.status()["orders"]) <= policy.max_prefight_attempts


def test_debut_fighter_blocked_but_one_fight_allowed(tmp_path):
    engine = TradingEngine(Ledger(tmp_path / "h.db"), Exchange())
    debut, one = card(), card()
    debut["bouts"][0]["f1_ufc_fights"] = 0
    one["bouts"][0]["f1_ufc_fights"] = 1
    engine.configure(request(), debut)
    engine.update_feed(feed())
    engine.start()
    engine.tick()
    assert "history" in engine.status()["decisions"][0]["reason"]
    engine.stop()
    engine.configure(request(), one)
    engine.start()
    engine.update_feed(feed())
    engine.tick()
    assert engine.status()["orders"]


def test_pre_fight_abstains_without_a_line(tmp_path):
    engine = TradingEngine(Ledger(tmp_path / "line.db"), Exchange())
    bare = card()
    bare["bouts"][0]["p_market"] = None
    engine.configure(request(), bare)
    engine.update_feed(feed())
    engine.start()
    engine.tick()
    assert not engine.status()["orders"]
    assert "No sportsbook line" in engine.status()["decisions"][0]["reason"]


def with_odds(message, first, second):
    message["data"][0]["fighter_a"]["odds"] = first
    message["data"][0]["fighter_b"]["odds"] = second
    return message


def test_pre_fight_bets_the_line_nudged_by_skill_not_the_card_pick(tmp_path):
    engine = TradingEngine(Ledger(tmp_path / "stack.db"), Exchange())
    priced = card()
    priced["bouts"][0].update(p_skill=0.8, p_market=0.6, p_f1_wins=0.42)
    engine.configure(request(), priced)
    engine.update_feed(feed())
    engine.start()
    engine.tick()
    decision = engine.status()["decisions"][0]
    assert decision["action"] == "paper" and decision["line"] == "card line"
    assert D(str(decision["p_f1"])) == pure_stack(D("0.8"), D("0.6"))


def test_the_live_espn_moneyline_replaces_the_card_line(tmp_path):
    engine = TradingEngine(Ledger(tmp_path / "live.db"), Exchange())
    bare = card()
    bare["bouts"][0].update(p_skill=0.8, p_market=None)
    engine.configure(request(), bare)
    engine.update_feed(with_odds(feed(), "-300", "+240"))
    engine.start()
    engine.tick()
    decision = engine.status()["decisions"][0]
    line = moneyline_probability("-300", "+240")
    assert decision["action"] == "paper" and decision["line"] == "live sportsbook line"
    assert D(str(decision["p_f1"])) == pure_stack(D("0.8"), line)


def test_moneylines_become_a_vig_free_probability_or_nothing():
    assert moneyline_probability("-205", "+170") == D("0.644729")
    assert moneyline_probability("EVEN", "-120") < D("0.5")
    assert moneyline_probability("+170", "-205") == 1 - moneyline_probability("-205", "+170")
    for broken in ((None, "+170"), ("", "+170"), ("-205", "abc"), ("-50", "+170"),
                   ("+900", "+900"), ("-2000", "-2000")):
        assert moneyline_probability(*broken) is None


def cheap(exchange, yes_ask, yes_bid):
    exchange.get_orderbook = lambda ticker: {"orderbook_fp": {
        "yes_dollars": [[yes_bid, "100.00"]],
        "no_dollars": [[f"{1 - float(yes_ask):.4f}", "100.00"]]}}


def test_a_longshot_under_the_price_floor_is_never_bought(tmp_path):
    exchange = Exchange()
    engine = TradingEngine(Ledger(tmp_path / "floor.db"), exchange)
    dog = card()
    # 0.35 stacks to about 31%: past the 5-cent underdog bar at 20 cents.
    dog["bouts"][0].update(p_skill=0.35, p_market=0.35)
    engine.configure(request(), dog)
    cheap(exchange, "0.1500", "0.1400")
    engine.update_feed(feed())
    engine.start()
    engine.tick()
    assert not engine.status()["orders"]
    assert "Longshot" in engine.status()["decisions"][0]["reason"]
    cheap(exchange, "0.2000", "0.1900")
    engine.last_attempt.clear()
    engine.tick()
    assert engine.status()["orders"]


def test_the_other_side_of_a_held_fight_is_never_bought(tmp_path):
    exchange = Exchange()
    engine = TradingEngine(Ledger(tmp_path / "sides.db"), exchange)
    engine.configure(request(), card())
    engine.update_feed(feed())
    engine.start()
    engine.tick()
    assert [o["side"] for o in engine.status()["orders"]] == ["yes"]
    # The price flips: now only the other fighter looks cheap.
    cheap(exchange, "0.9700", "0.9600")
    engine.last_attempt.clear()
    engine.tick()
    assert [o["side"] for o in engine.status()["orders"]] == ["yes"]
    assert "Sticking with Alpha Fighter" in engine.status()["decisions"][0]["reason"]


def test_results_turn_fills_into_a_profit_tally(tmp_path):
    engine = TradingEngine(Ledger(tmp_path / "pnl.db"), Exchange())
    engine.configure(request(), card())
    engine.update_feed(feed())
    engine.start()
    engine.tick()
    order = engine.status()["orders"][0]
    open_tally = engine.status()["results"]
    assert open_tally["profit_dollars"] == "0.00"
    assert D(open_tally["open_cost_dollars"]) == D(order["cost_dollars"])
    final = feed()
    final["data"][0].update(status="final", winner="Alpha Fighter")
    final["data"][0]["fighter_a"]["winner"] = True
    engine.update_feed(final)
    won = engine.status()["results"]
    contracts = D(order["filled_count"])
    assert D(won["returned_dollars"]) == contracts
    assert D(won["profit_dollars"]) == (contracts - D(order["cost_dollars"])).quantize(D("0.01"))
    assert won["markets"]["WIN-0"]["outcome"] == "won"
    # The result survives a restart: it is in the ledger, not only in the feed.
    reloaded = TradingEngine(engine.ledger, Exchange())
    assert reloaded.status()["results"]["profit_dollars"] == won["profit_dollars"]


def test_a_draw_pays_half_and_a_loss_pays_nothing():
    from octagon.trading.pnl import bout_result, session_results

    mappings = [{"ticker": "T", "bout_id": "9", "f1": "Alpha Fighter", "f2": "Bravo Fighter",
                 "yes_fighter": "Alpha Fighter"}]
    orders = [{"ticker": "T", "side": "no", "status": "filled", "filled_count": "4.00",
               "cost_dollars": "1.20"}]
    bout = {"bout_id": "9", "status": "final", "method": "Decision - Majority Draw"}
    draw = session_results(orders, mappings, {"9": bout_result(bout, None)})
    assert draw["returned_dollars"] == "2.00" and draw["markets"]["T"]["outcome"] == "split"
    lost = session_results(orders, mappings, {"9": bout_result(bout | {"method": "KO/TKO"},
                                                              "Alpha Fighter")})
    assert lost["profit_dollars"] == "-1.20" and lost["markets"]["T"]["outcome"] == "lost"
    # A final bout with no winner yet is not a split unless ESPN says draw or no-contest.
    assert bout_result(bout | {"method": "KO/TKO"}, None) is None
    assert bout_result(bout | {"status": "in_progress"}, "Alpha Fighter") is None


def test_the_edge_uses_the_fee_kalshi_charges_and_the_reservation_stays_whole_cents():
    from octagon.trading.risk import charged_fee, edge_of, taker_fee

    # Three real fills from the November 7 ledger: (price, contracts, fee charged).
    for price, count, charged in (("0.33", 3, "0.0465"), ("0.68", 1, "0.0153"), ("0.27", 1, "0.0138")):
        assert charged_fee(D(price), count, D(1)) == D(charged)
        assert taker_fee(D(price), count, D(1)) >= D(charged)
    policy = RiskPolicy(draw_settlement_rate=D(0))
    reserve, edge, _ = edge_of(D("0.72"), D("0.68"), D(1), policy)
    assert reserve == D("0.70")                      # 68 cents plus a whole-cent fee
    assert edge == D("0.72") - D("0.68") - D("0.0153")  # judged on the real fee
    sized = candidate(probability=D("0.75"), price=D("0.68"), allowance=D("7.00"))
    assert sized.count == 10 and sized.reserved_cost == D("7.00")
    assert sized.estimated_cost == D("6.80") + charged_fee(D("0.68"), 10, D(1))


def test_an_unchanged_fight_packet_is_journaled_once(tmp_path):
    seen = []
    engine = TradingEngine(Ledger(tmp_path / "journal.db"), Exchange(),
                           record=lambda kind, data: seen.append(kind))
    packet = feed()
    packet["meta"]["fingerprint"] = "same"
    for _ in range(5):
        engine.update_feed(packet)
    assert seen.count("fight_feed") == 1
    packet = feed()
    packet["meta"]["fingerprint"] = "changed"
    engine.update_feed(packet)
    assert seen.count("fight_feed") == 2
    # Without a fingerprint the content itself is compared.
    bare = feed()
    engine.update_feed(bare)
    engine.update_feed(copy.deepcopy(bare) | {"meta": bare["meta"] | {"seq": 99}})
    assert seen.count("fight_feed") == 3


def backdate(engine, seconds):
    with engine.ledger.connection() as db:
        db.execute("UPDATE orders SET created_at = datetime('now', ?)", (f"-{seconds} seconds",))


def test_an_order_that_never_reached_kalshi_is_released_and_trading_resumes(tmp_path):
    engine, exchange = demo_engine(tmp_path)
    exchange.raise_on_submit = KalshiTransportError("timeout", ambiguous=True)
    engine.start()
    engine.tick()
    exchange.raise_on_submit = None
    engine.tick()
    # Too soon to conclude anything: the money stays reserved and nothing new is sent.
    assert D(engine.status()["event"]["reserved_dollars"]) > 0 and len(exchange.sent) == 1
    backdate(engine, 120)
    engine.last_attempt.clear()
    engine.tick()
    orders = engine.status()["orders"]
    lost = next(o for o in orders if o["id"] == exchange.sent[0])
    assert lost["status"] == "unfilled" and D(lost["cost_dollars"]) == 0
    assert D(engine.status()["event"]["reserved_dollars"]) == 0
    assert engine.running.is_set()
    assert len(exchange.sent) == 2  # and the same pass carried on with a new attempt
    assert "Confirming" not in engine.status()["message"]  # the notice clears with the order


def test_an_unfound_order_is_kept_when_the_account_shows_it_filled(tmp_path):
    engine, exchange = demo_engine(tmp_path)
    exchange.raise_on_submit = KalshiTransportError("timeout", ambiguous=True)
    engine.start()
    engine.tick()
    # The request timed out, yet the contracts are in the account.
    exchange.positions = [{"ticker": "WIN-0", "position_fp": "3.00"}]
    backdate(engine, 120)
    engine.tick()
    assert D(engine.status()["event"]["reserved_dollars"]) > 0
    assert engine.status()["orders"][0]["status"] == "unknown"
    assert len(exchange.sent) == 1


def test_market_details_are_reused_between_passes_but_prices_never_are(tmp_path):
    exchange = Exchange()
    calls = {"market": 0, "book": 0}
    plain_market = exchange.get_market

    def market(ticker):
        calls["market"] += 1
        return plain_market(ticker)

    def book(ticker):
        calls["book"] += 1
        # Priced so that nothing is ever bought: every pass just looks.
        return {"orderbook_fp": {"yes_dollars": [["0.8900", "100.00"]], "no_dollars": [["0.1000", "100.00"]]}}

    exchange.get_market, exchange.get_orderbook = market, book
    engine = TradingEngine(Ledger(tmp_path / "cache.db"), exchange)
    engine.configure(request(), card())
    configured = calls["market"]
    engine.update_feed(feed())
    engine.start()
    for _ in range(4):
        engine.tick()
    assert calls["market"] == configured + 1   # fetched once, then reused
    assert calls["book"] >= 4                   # a fresh price every pass
    # A cached market that has reached its close is still refused, by the clock.
    stamp, details, multiplier = engine._contexts["WIN-0"]
    engine._contexts["WIN-0"] = (stamp, details | {"close_time": iso(10)}, multiplier)
    engine.tick()
    assert "clos" in engine.status()["decisions"][0]["reason"]


def test_protecting_winnings_shrinks_every_cap_not_just_the_next_order():
    common = dict(budget=D(12), remaining=D(12), phase_available=D(12), phase_pool=D(12),
                  open_bouts=2, phase_bout_spent=D(0), bout_spent=D(0), policy=RiskPolicy())
    full = bout_allowance(kelly=D("0.90"), **common)
    assert full == D(3)                                               # the 25% ceiling
    assert bout_allowance(kelly=D("0.90"), stake_share=D("0.5"), **common) == D("1.5")
    # A retry after the half-size buy gets nothing more: the cap itself is halved.
    assert bout_allowance(kelly=D("0.90"), stake_share=D("0.5"),
                          **common | dict(phase_bout_spent=D("1.5"), bout_spent=D("1.5"))) == 0


def _won_first_fight(tmp_path, name, protect_at, book=None):
    """A two-fight card whose first fight already won $270 on a $200 budget."""
    exchange = Exchange()
    if book is not None:
        exchange.get_orderbook = book
    engine = TradingEngine(Ledger(tmp_path / name), exchange,
                           policy=RiskPolicy(protect_profit_at=D(protect_at)))
    engine.configure(request(two=True), card())
    with engine.ledger.connection() as db:
        db.execute(
            "INSERT INTO orders(id,session_id,bout_id,ticker,side,count,price,reserved,spent,status,filled_count) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            ("seed", engine.session_id, "1", "WIN-0", "yes", 300, "0.1000", 0, 30_000_000,
             "paper_filled", "300"))
    final = feed()
    final["data"][0].update(status="final", winner="Alpha Fighter")
    final["data"][0]["fighter_a"]["winner"] = True
    engine.update_feed(final)
    engine.start()
    engine.tick()
    return engine


def _second_fight(engine):
    return sum(D(o["cost_dollars"]) for o in engine.status()["orders"] if o["bout_id"] == "2")


def test_after_a_60_percent_night_the_rest_of_the_card_bets_half_size(tmp_path):
    normal = _won_first_fight(tmp_path, "normal.db", "0")
    careful = _won_first_fight(tmp_path, "careful.db", "0.60")
    assert normal.status()["protecting_profit"] is None
    assert careful.status()["protecting_profit"] == "270.00"        # 300 paid - $30 cost
    assert "Protecting winnings" in careful.status()["message"]
    assert _second_fight(normal) > 0
    assert 0 < _second_fight(careful) <= _second_fight(normal) / 2 + D("0.51")
    assert _second_fight(careful) <= D(200) * careful.policy.max_bout_fraction / 2


def test_open_bets_do_not_count_toward_the_mark(tmp_path):
    # Only finished fights count: bets still riding are not winnings yet.
    engine = TradingEngine(Ledger(tmp_path / "x.db"), Exchange(),
                           policy=RiskPolicy(protect_profit_at=D("0.01")))
    engine.configure(request(two=True), card())
    engine.update_feed(feed())
    engine.start()
    engine.tick()
    assert engine.status()["orders"]
    engine.tick()
    assert engine.status()["protecting_profit"] is None


def test_protecting_winnings_raises_the_edge_bar(tmp_path):
    from octagon.trading.risk import edge_of

    probe = _won_first_fight(tmp_path, "probe.db", "0")
    decision = next(d for d in probe.status()["decisions"] if d["ticker"] == "WIN-1")
    p_yes = D(str(decision["p_f1"]))
    policy = RiskPolicy()
    # The cheapest YES ask that leaves 3 to 5 cents of edge after fees.
    ask = next(a for a in (p_yes - D(c) / 100 for c in range(3, 8))
               if policy.min_net_edge <= edge_of(p_yes, a.quantize(D("0.01")), D(1), policy)[1]
               < policy.protected_min_edge).quantize(D("0.01"))

    def book(ticker):
        # YES ask = 1 - best NO bid; a one-cent spread.
        return {"orderbook_fp": {"yes_dollars": [[str(ask - D("0.01")), "100.00"]],
                                 "no_dollars": [[str(1 - ask), "100.00"]]}}

    normal = _won_first_fight(tmp_path, "normal.db", "0", book)
    careful = _won_first_fight(tmp_path, "careful.db", "0.60", book)
    assert _second_fight(normal) > 0
    assert _second_fight(careful) == 0
    reason = next(d for d in careful.status()["decisions"] if d["ticker"] == "WIN-1")["reason"]
    assert "needs 5¢" in reason


def test_an_underdog_needs_five_cents_and_a_favourite_three():
    policy = RiskPolicy()
    # About 4 cents of edge either way after the taker fee.
    assert candidate(probability=D("0.36"), price=D("0.30")) is None
    assert candidate(probability=D("0.66"), price=D("0.60")) is not None
    assert candidate(probability=D("0.38"), price=D("0.30")) is not None
    assert required_edge(D("0.49"), policy) == D("0.05")
    assert required_edge(D("0.50"), policy) == D("0.03")


def test_a_resting_bid_pays_the_maker_fee_and_reserves_the_taker_fee():
    taker = candidate(probability=D("0.62"), price=D("0.56"))
    maker = candidate(probability=D("0.62"), price=D("0.56"), maker=True)
    assert maker.maker and not taker.maker
    assert maker.net_edge > taker.net_edge
    assert maker.reserved_cost == taker.reserved_cost
    assert maker.estimated_cost < taker.estimated_cost


def wide_book(exchange, yes_bid="0.5500", yes_ask="0.6000"):
    exchange.get_orderbook = lambda ticker: {"orderbook_fp": {
        "yes_dollars": [[yes_bid, "100.00"]],
        "no_dollars": [[f"{1 - float(yes_ask):.4f}", "100.00"]]}}


def resting_engine(tmp_path, *, two=False, mode="demo"):
    exchange = Exchange()
    wide_book(exchange)
    engine = TradingEngine(Ledger(tmp_path / "rest.db"), exchange, mode=mode)
    engine.sleep = lambda seconds: None
    near = card()
    for bout in near["bouts"]:
        # Stacks to about 61%: short of 3 cents at the 60-cent ask after the
        # taker fee, past it at a 56-cent bid with the maker fee.
        bout.update(p_skill=0.59, p_market=0.59)
    engine.configure(request(two=two), near)
    engine.update_feed(feed())
    engine.start()
    return engine, exchange


def test_a_thin_edge_rests_a_bid_instead_of_crossing(tmp_path):
    engine, exchange = resting_engine(tmp_path)
    engine.tick()
    [order] = engine.status()["orders"]
    assert order["status"] == "resting" and order["price"] == "0.5600"
    assert not exchange.sent and len(exchange.resting) == 1
    assert 0 < exchange.resting[0][3] - time.time() <= RiskPolicy().maker_rest_seconds
    assert "posted" in engine.status()["decisions"][0]["reason"]
    engine.update_feed(feed())
    engine.tick()
    assert len(exchange.resting) == 1  # managed, not re-bid
    assert "resting" in engine.status()["decisions"][0]["reason"]


def test_a_resting_bid_does_not_hold_up_other_fights(tmp_path):
    engine, exchange = resting_engine(tmp_path, two=True)
    engine.tick()
    engine.update_feed(feed())
    engine.tick()
    assert [o["status"] for o in engine.status()["orders"]] == ["resting", "resting"]
    assert len(exchange.resting) == 2


def test_a_resting_bid_that_fills_is_booked(tmp_path):
    engine, exchange = resting_engine(tmp_path)
    engine.tick()
    client_id, price, count, _ = exchange.resting[0]
    exchange.orders[client_id].update(status="executed", fill_count_fp=f"{count}.00",
                                      remaining_count_fp="0.00")
    exchange.fills[client_id] = [{
        "fill_id": "f1", "order_id": client_id, "ticker": "WIN-0", "outcome_side": "yes",
        "book_side": "bid", "count_fp": f"{count}.00", "yes_price_dollars": str(price),
        "fee_cost": "0.01"}]
    engine.update_feed(feed())
    engine.tick()
    [order] = engine.status()["orders"]
    assert order["status"] == "demo_filled" and order["reserved"] == 0
    assert D(order["filled_count"]) == count


def test_a_resting_bid_is_pulled_when_the_fight_starts(tmp_path):
    engine, exchange = resting_engine(tmp_path)
    engine.tick()
    started = feed()
    started["data"][0]["status"] = "in_progress"
    engine.update_feed(started)
    engine.tick()
    assert exchange.canceled == [exchange.resting[0][0]]
    [order] = engine.status()["orders"]
    assert order["status"] == "unfilled" and order["reserved"] == 0


def test_a_resting_bid_is_pulled_when_its_time_is_up(tmp_path):
    engine, exchange = resting_engine(tmp_path)
    engine.tick()
    engine.policy = replace(engine.policy, maker_rest_seconds=-10.0)
    engine.update_feed(feed())
    engine.tick()
    assert exchange.canceled
    assert engine.status()["orders"][0]["status"] == "unfilled"


def test_a_resting_bid_is_pulled_when_the_edge_is_gone(tmp_path):
    engine, exchange = resting_engine(tmp_path)
    engine.tick()
    # The sportsbook moves to 50-50: no edge left at 56 cents.
    engine.update_feed(with_odds(feed(), "+100", "-100"))
    engine.tick()
    assert exchange.canceled
    assert "Pulled" in engine.status()["decisions"][0]["reason"]


def test_paper_mode_never_rests_a_bid(tmp_path):
    engine, exchange = resting_engine(tmp_path, mode="paper")
    engine.tick()
    assert not engine.status()["orders"] and not exchange.resting
    assert "No edge" in engine.status()["decisions"][0]["reason"]
