"""Deterministic buy-only sizing in dollars (never binary floats).

Budget use is card-wide: every fight still to be decided gets an equal slice of
the money left for its phase, and a fight's bet is its slice scaled by how
strong the edge is (its Kelly fraction relative to ``full_slice_kelly``). Money
from fights the bot passes on flows to the fights that are left.
"""

from dataclasses import dataclass
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal, InvalidOperation

ZERO = Decimal("0")
ONE = Decimal("1")
CENT = Decimal("0.01")
FEE_STEP = Decimal("0.0001")
TAKER_RATE = Decimal("0.07")
# Kalshi's maker rate on series that charge makers at all: a quarter of the
# taker rate. Assumed for every series, so a maker edge is never overstated.
MAKER_RATE = Decimal("0.0175")
HALF = Decimal("0.5")


def decimal(value: object) -> Decimal:
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("Expected a finite decimal number") from exc
    if not result.is_finite():
        raise ValueError("Expected a finite decimal number")
    return result


def money(value: object) -> Decimal:
    result = decimal(value)
    if result < ZERO or result != result.quantize(CENT):
        raise ValueError("Amount must be nonnegative dollars with at most two decimal places")
    return result


@dataclass(frozen=True)
class RiskPolicy:
    # Optional extra margin subtracted from the model probability (0 = trust it).
    probability_haircut: Decimal = Decimal("0")
    # Share of fights that settle at 50 cents (draw / no-contest) under the
    # KXUFCFIGHT rules: 70 of 3,941 UFC fights from 2019 on. Expected payout is
    # p + d * (0.5 - p): favorites get cheaper, underdogs get a little dearer.
    draw_settlement_rate: Decimal = Decimal("0.018")
    # Off until a scorecard shows pre-fight closing-line value at or above zero.
    # When on, a pre-fight buy also has to beat a same-time sportsbook.
    venue_lag: bool = False
    min_venue_lag: Decimal = Decimal("0.02")
    max_book_gap: Decimal = Decimal("0.08")
    # Minimum expected profit per $1 contract after the reserved taker fee.
    min_net_edge: Decimal = Decimal("0.03")
    # A side priced under 50 cents needs this much instead. On 1,032 fights
    # from 2024-2026, buying every underdog at the fair closing price plus the
    # taker fee returned -12.8% and every favourite +0.8%; favourites won 2-5
    # points more often than their price in every bucket. The December 5 loss
    # was in-fight underdog buys.
    underdog_min_edge: Decimal = Decimal("0.05")
    # Before a fight, when buying at the ask does not clear the edge, post a
    # bid one cent above the best bid (post-only, so it never crosses) and
    # leave it this long. A resting bid pays the maker fee, a quarter of the
    # taker fee, and no spread. It is pulled when the fight starts or the edge
    # at its price is gone. Never in-fight and never in paper mode.
    maker_orders: bool = True
    maker_rest_seconds: float = 45.0
    # Never pay less than this for a contract. On 697 priced validation fights
    # the model's longshot buys under 20 cents returned -52%, and a one-cent fee
    # is a fifth of a five-cent contract.
    min_price: Decimal = Decimal("0.20")
    # In-fight only: never pay more than this. On the three real-money nights
    # through November 14, 2026 the seven in-fight buys at 75 cents or more lost
    # $16.05 of $18.55; every other bet together made $20.28. At 85 cents the
    # fighter must win 86% of the time to break even, and ESPN's stats trail
    # the knockdown that usually beats a favourite mid-fight.
    max_inplay_price: Decimal = Decimal("0.75")
    # In-fight only: skip a side whose ask fell this much inside the window.
    # ESPN stats trail the broadcast, so a sliding price is news the model
    # has not seen yet.
    max_price_drop: Decimal = Decimal("0.05")
    price_window_seconds: float = 90.0
    # Watch a live market this long before the first mid-round buy.
    min_price_watch_seconds: float = 15.0
    # How often a live bout's book is sampled for that check.
    price_sample_seconds: float = 3.0
    # A bet with this Kelly fraction gets exactly one slice; stronger edges get
    # more, up to max_slice_multiple slices.
    full_slice_kelly: Decimal = Decimal("0.10")
    max_slice_multiple: Decimal = Decimal("2")
    # Hard ceiling on all spending on one fight (every phase), share of budget.
    max_bout_fraction: Decimal = Decimal("0.25")
    # A fight also never gets more than this share of its Kelly stake (the
    # stake that grows a bankroll fastest if the edge is exactly right). Half,
    # because the edge is an estimate and betting past Kelly loses money even
    # when the model is good. Without this the last fights of a card took
    # whatever budget was left, however thin their edge.
    kelly_share: Decimal = Decimal("0.5")
    # Protect a good night: once fights that have finished show a profit of
    # this share of the budget, the rest of the card bets smaller and only on
    # bigger edges (0 = off). On November 21, 2026 the bot was up $43.60 on
    # $70 by mid-card, then gave back $17 on later bets; half stakes from
    # there would have kept about $8.50 more. Every bet still has to clear its
    # own edge, so this trades a little expected profit for keeping a big win.
    protect_profit_at: Decimal = Decimal("0.60")
    protected_stake_share: Decimal = Decimal("0.5")
    protected_min_edge: Decimal = Decimal("0.05")
    # With in-fight trading on, pre-fight bets may use at most 1 - this share.
    inplay_reserve: Decimal = Decimal("0.30")
    # An order Kalshi never acknowledged and that cannot be found for this long
    # is treated as never sent, once the account's holdings confirm it.
    lost_order_seconds: float = 90.0
    # A missed or partly filled order is retried while the edge lasts.
    max_prefight_attempts: int = 6
    prefight_retry_seconds: float = 30.0
    max_break_attempts: int = 3
    break_retry_seconds: float = 4.0
    # Live rounds reprice off the clock. A few spaced buys per round, so the
    # bot cannot keep averaging down into a price that is collapsing.
    max_live_attempts: int = 3
    live_retry_seconds: float = 30.0
    # Both fighters need this many UFC fights for skill-model forecasts (0 = allow debuts).
    min_ufc_fights: int = 1
    max_spread: Decimal = Decimal("0.08")
    max_contracts: int = 1000
    max_feed_age_seconds: float = 10.0
    max_source_age_seconds: float = 15.0
    max_book_age_seconds: float = 5.0
    # How long a market's rules, fees and exchange status are reused. Prices never are.
    market_context_seconds: float = 20.0
    close_buffer_seconds: float = 60.0
    # In-fight: let ESPN settle round totals after the break begins.
    min_break_seconds: float = 10.0
    # ESPN keeps showing the break ~30 s into the next round; stay inside the real 60 s.
    max_break_seconds: float = 40.0
    prefight_capture_seconds: float = 10.0
    prefight_max_age_seconds: float = 6 * 3600.0


@dataclass(frozen=True)
class Candidate:
    side: str
    probability: Decimal
    price: Decimal
    count: int
    reserved_cost: Decimal
    estimated_cost: Decimal
    net_edge: Decimal
    maker: bool = False


def required_edge(price: Decimal, policy: RiskPolicy) -> Decimal:
    """The edge a buy at ``price`` must clear: more for an underdog."""
    if price < HALF:
        return max(policy.min_net_edge, policy.underdog_min_edge)
    return policy.min_net_edge


def taker_fee(price: Decimal, count: int, multiplier: Decimal) -> Decimal:
    """The fee to *reserve*: the quadratic taker fee rounded up to a whole cent.

    Deliberately more than Kalshi charges, so a reservation always covers the
    order however its fills are split. Use ``charged_fee`` to judge an edge.
    """
    return (TAKER_RATE * multiplier * count * price * (ONE - price)).quantize(
        CENT, rounding=ROUND_CEILING
    )


def charged_fee(price: Decimal, count: int | Decimal, multiplier: Decimal) -> Decimal:
    """The fee Kalshi charges: 7% × contracts × price × (1 − price), rounded up
    to a hundredth of a cent.

    Checked against all 38 real fills in the ledger through November 7, 2026:
    every one matched to the last digit. The whole-cent figure in ``taker_fee``
    overstated them by 0.44 cents a contract, which hid real edges.
    """
    return (TAKER_RATE * multiplier * count * price * (ONE - price)).quantize(
        FEE_STEP, rounding=ROUND_CEILING
    )


def maker_fee(price: Decimal, count: int | Decimal, multiplier: Decimal) -> Decimal:
    """The fee a resting order pays when it fills, rounded like ``charged_fee``."""
    return (MAKER_RATE * multiplier * count * price * (ONE - price)).quantize(
        FEE_STEP, rounding=ROUND_CEILING
    )


def edge_of(probability: Decimal, price: Decimal, fee_multiplier: Decimal,
            policy: RiskPolicy, *, maker: bool = False) -> tuple[Decimal, Decimal, Decimal]:
    """(dollars to reserve per contract, net edge, Kelly fraction) for buying at price.

    The reservation uses the whole-cent taker fee so the budget can never be
    overrun, even for a resting order. The edge and Kelly use the fee Kalshi
    actually charges: the taker fee, or the maker fee for a resting order.
    """
    unit_cost = price + taker_fee(price, 1, fee_multiplier)
    fee = maker_fee if maker else charged_fee
    true_cost = price + fee(price, 1, fee_multiplier)
    belief = min(ONE, max(ZERO, probability - policy.probability_haircut))
    payout = contract_payout(belief, policy.draw_settlement_rate)
    edge = max(ZERO, payout) - true_cost
    kelly = max(ZERO, edge / (ONE - true_cost)) if true_cost < ONE else ZERO
    return unit_cost, edge, kelly


def contract_payout(probability: Decimal, draw_rate: Decimal) -> Decimal:
    """Expected $1-contract payout when draws and no-contests pay 50 cents.

    ``probability`` is P(this side wins | a decisive result is not required).
    The training labels are decisive, so pass P(win) and the measured draw rate.
    """
    if not ZERO <= draw_rate < ONE:
        raise ValueError("Draw settlement rate must be in [0, 1)")
    return probability + draw_rate * (Decimal("0.5") - probability)


def bout_allowance(*, kelly: Decimal, budget: Decimal, remaining: Decimal,
                   phase_available: Decimal, phase_pool: Decimal, open_bouts: int,
                   phase_bout_spent: Decimal, bout_spent: Decimal,
                   policy: RiskPolicy, unit_cost: Decimal = ZERO,
                   stake_share: Decimal = ONE) -> Decimal:
    """Dollars this fight may still use now.

    phase_pool: money for fights still open in this phase (unspent phase money
    plus what this phase already put on those open fights), split evenly.
    A fight with an edge and nothing on it yet in this phase may always buy one
    contract, so small budgets spread over long cards still trade.
    stake_share shrinks every per-fight target and cap (not the money left), so
    retries cannot creep back up to the full-size stake.
    """
    if open_bouts < 1 or kelly <= ZERO:
        return ZERO
    conviction = min(policy.max_slice_multiple, kelly / policy.full_slice_kelly)
    target = phase_pool / open_bouts * conviction * stake_share
    kelly_stake = budget * kelly * policy.kelly_share * stake_share
    if phase_bout_spent <= ZERO:
        target = max(target, unit_cost)
    if bout_spent <= ZERO:
        # One contract is always allowed, or a small budget could never bet.
        kelly_stake = max(kelly_stake, unit_cost)
    return max(ZERO, min(
        remaining,
        phase_available,
        budget * policy.max_bout_fraction * stake_share - bout_spent,
        kelly_stake - bout_spent,
        target - phase_bout_spent,
    ))


def size_candidate(
    *,
    side: str,
    probability: Decimal,
    price: Decimal,
    depth: Decimal,
    spread: Decimal,
    allowance: Decimal,
    fee_multiplier: Decimal,
    policy: RiskPolicy,
    maker: bool = False,
) -> Candidate | None:
    """Buy only at displayed executable depth, within the dollar allowance.

    A resting (maker) order has no displayed depth to respect; pass
    ``policy.max_contracts`` as ``depth``.
    """
    values = (probability, price, depth, spread, allowance, fee_multiplier)
    if any(not v.is_finite() for v in values):
        return None
    if side not in {"yes", "no"} or not ZERO < probability < ONE or not ZERO < price < ONE:
        return None
    if min(depth, allowance, fee_multiplier) <= ZERO:
        return None
    if not ZERO <= spread <= policy.max_spread:
        return None
    unit_cost, edge, _ = edge_of(probability, price, fee_multiplier, policy, maker=maker)
    if unit_cost >= ONE or edge < required_edge(price, policy):
        return None
    count = min(
        policy.max_contracts,
        int(depth.to_integral_value(rounding=ROUND_FLOOR)),
        int((allowance / unit_cost).to_integral_value(rounding=ROUND_FLOOR)),
    )
    if count < 1:
        return None
    fee = maker_fee if maker else charged_fee
    return Candidate(
        side, probability, price, count, unit_cost * count,
        price * count + fee(price, count, fee_multiplier), edge, maker,
    )
