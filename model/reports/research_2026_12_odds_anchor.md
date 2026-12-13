# How other MMA models work, and what changed here

13 December 2026, after UFC 335 (picks 6 of 12, bot −$1.87).

## UFC 335 in one line

The betting favourite also went 6 of 12. Oliveira, Pavlovich, Green, Pasley,
Wellmaker and Dyer were all favourites and all lost. One night of upsets is
noise; the numbers below use 1,000+ fights.

## What other models do

| Source | Approach | Against the betting line |
|---|---|---|
| Fight Matrix 2026 scorecard | Elo, Glicko-1, WHR ratings | Ranks fighters well, loses to the line as a probability because it is over-confident. Bets where the rating disagreed with the books went 4 of 23. |
| dylanmryan/mma-prediction | Elo → XGBoost + neural net, strict time splits | Line log loss 0.610 vs model 0.646. Adding the model on top of the closing line: −0.0006, inside noise. |
| Vincent-Onggo/ufc-fight-prediction | LightGBM, walk-forward calibration | Brier 0.1992 vs line 0.2024; ROI +5% with a CI from −7% to +10%. |
| plwp/mma-betting | Glicko-2 + Elo + rolling stats, stacked with the market logit | Log loss 0.600 vs line 0.604. Line moves at sharp books were an idea, never tested. |
| CMU capstone, Fightful | Logistic / random effects | 1–2 points of accuracy over the favourite at best. |

The pattern: serious models anchor on the market and let the model move it a
little. None that publishes honest time-split numbers beats the closing line
by more than noise. The ones that pick against the line lose.

Sources: [Fight Matrix](https://www.fightmatrix.com/2026/12/10/fight-matrixs-2026-model-scorecard-how-elo-glicko-1-and-whr-performed-against-the-betting-line/),
[dylanmryan](https://github.com/dylanmryan/mma-prediction),
[Vincent-Onggo](https://github.com/Vincent-Onggo/ufc-fight-prediction),
[plwp](https://github.com/plwp/mma-betting),
[Edge Lab](https://dev.to/edgelab/ufc-underdog-roi-i-tracked-500-fights-to-find-systematic-mispricings-51oi),
[Kalshi UFC picks](https://kalshi.com/ufc/picks).

## New data: ESPN closing lines, 2023–2026

The odds table stopped at September 2023, so nothing after that had ever been
scored against a price. ESPN's core API keeps opening and closing moneylines
per fight. `notebooks/espn_odds/espn_odds_backfill.py` pulled them:
1,032 of 1,540 test-era fights (2024 to September 2026) matched. Coverage has
a gap from February to August 2026. Saved to
`data/processed/espn_odds_2023_2026.parquet` (not tracked by git).

## Results on 1,031 priced fights, 2024–2026

| Number | Log loss | Winners picked |
|---|---:|---:|
| Closing line, vig removed | 0.5922 | 69.8% |
| Opening line | 0.6008 | 67.8% |
| Model alone (what the website showed) | 0.6317 | 64.6% |
| Stack, current artifact (a 1.004, b 0.212) | **0.5908** | 69.7% |
| Stack with research_weight 0.55 (old market_aware) | 0.5942 | 69.8% |

- The stack beats the line by 0.0027 log loss (95% event bootstrap
  −0.0071 to +0.0020). Real but small; it is not a betting edge by itself.
- research_weight 0.55, which pulls veterans back toward the model, makes it
  worse than the line. Set to 0.
- Refit on 2024 only, tested on 2025–26: a 1.067, b 0.24. Same skill weight.
  a above 1 means the market is slightly too timid on favourites.
- Line movement adds nothing once you have the close (movers won 62.7%; the
  close said 62.2%).

2026 live cards (22 cards, 167 priced, scored fights): model alone 62.9%,
line 68.9%, stack 70.1%. When the model and the line picked different
fighters (41 fights), the model was right 37% of the time.

## Favourites and underdogs at Kalshi prices

Buying every fight at the fair closing price plus Kalshi's taker fee:

| Side | Fights | ROI |
|---|---:|---:|
| Every favourite | 1,032 | +0.8% |
| Every underdog | 1,032 | −12.8% |
| Stack edge ≥ 2¢ after fee | 332 | +1.8% |
| Stack edge ≥ 3¢ after fee | 149 | +2.3% |

Favourites won 2–5 points more often than their price said in every bucket.
Underdogs are where the money goes, which matches December 5.

## What changed

- `config.yaml`: `prediction.mode` skill_only → market_aware,
  `model.research_weight` 0.55 → 0. Picks on the site become the stack when
  a line exists and the model alone when none does. Takes effect at the next
  `octagon train` (the weekend `prepare` runs it), because the weight is frozen
  into the artifact.
- `frontend/src/components/ModelPicks.tsx`: the note under the picks says so.
- The bot (`trading/risk.py`, `engine.py`, `kalshi.py`, `ledger.py`):
  - **Underdog bar.** A side priced under 50¢ needs 5¢ of edge, not 3¢
    (`underdog_min_edge`). Replayed on December 12 it would have blocked the
    Hill buy (3.9¢ edge, won $2.45) and not the Phillips buys (9–12¢, lost
    $4.05). It rests on the 2024–26 pre-fight numbers above, not on last night.
  - **Resting bids before the fight.** When buying at the ask misses the
    edge, the bot posts a post-only bid one cent above the best bid for 45
    seconds (`maker_orders`, `maker_rest_seconds`). Its edge uses the maker
    fee (1.75% × P × (1−P), a quarter of the taker fee); the reservation
    still holds the whole-cent taker fee. The bid is pulled when the fight
    starts, its time is up, or the edge at its price is gone. A confirmed
    resting bid does not hold up orders on other fights. Never in-fight, never
    in paper mode. A stopped bot leaves a bid to Kalshi's own expiry.

## Not changed, worth deciding

1. **Bigger stakes where the edge is.** Taking more risk should mean more
   money on the few 3¢+ edges, not more bets on 1¢ ones. Lowering the 3¢ bar
   bets the disagreements that lose.
2. **In-fight underdogs.** The December 5 losses were in-fight underdog
   buys. Their decision journal has rotated out, so whether a 5¢ bar would
   have stopped them cannot be checked. December 12's in-fight underdog buys
   claimed 9–12¢, which suggests the in-fight model's confidence when it
   disagrees with the live price is the next thing to measure.
3. **Put ESPN odds in the database** so `train` refits the stack on
   2022–2026 instead of pre-2022 fights.
