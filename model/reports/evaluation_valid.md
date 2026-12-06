# Evaluation report — valid split

Generated 2026-11-20 03:31 UTC. Fights dated (2021-12-31, 2023-12-31]. Walk-forward windows: 2022-01-01->2022-06-30, 2022-07-01->2022-12-31, 2023-01-01->2023-06-30, 2023-07-01->2023-12-16

Verified artifact: calibration/blend through 2021-12-31; reusable GBM hyperparameters tuned through 2021-12-31; historical feature fingerprint `52697df2ef4cda74837b34dc65ddea4dd167a41130462bf94d8379118d0eaf41`.

| model | n | accuracy | log loss | Brier | ROC AUC | ECE | note |
|---|---|---|---|---|---|---|---|
| coin flip | 1010 | 0.5000 | 0.6931 | 0.2500 | 0.5000 | 0.0208 |  |
| better record | 1010 | 0.5713 | 10.4166 | 0.4015 | 0.5794 | 0.3762 |  |
| higher Elo | 1010 | 0.5564 | 0.6806 | 0.2437 | 0.5908 | 0.0313 |  |
| market (vig-free favorite) | 697 | 0.6793 | 0.6035 | 0.2084 | 0.7344 | 0.0475 | priced fights only |
| logistic regression (walk-forward) | 1010 | 0.6149 | 0.6539 | 0.2311 | 0.6600 | 0.0483 |  |
| GBM (walk-forward, tuned) | 1010 | 0.6010 | 0.6453 | 0.2274 | 0.6704 | 0.0381 |  |
| GBM + isotonic (fit on train-era OOS) | 1010 | 0.6025 | 0.6474 | 0.2283 | 0.6703 | 0.0477 |  |
| LR+GBM blend (w=0.25, tuned on train-era OOS) | 1010 | 0.6109 | 0.6452 | 0.2273 | 0.6722 | 0.0373 |  |
| logistic regression (priced subset) | 697 | 0.6313 | 0.6504 | 0.2292 | 0.6689 | 0.0578 | same fights as market row |
| GBM + isotonic (priced subset) | 697 | 0.6126 | 0.6433 | 0.2264 | 0.6764 | 0.0419 | same fights as market row |
| LR+GBM blend (priced subset) | 697 | 0.6155 | 0.6408 | 0.2253 | 0.6801 | 0.0459 | same fights as market row |
| market-aware stack (a=0.96, b=0.36) | 697 | 0.6829 | 0.6006 | 0.2075 | 0.7343 | 0.0538 | IS the odds + residual skill — never 'beat the odds' |
| shipped (stack + trap) | 1010 | 0.6490 | 0.6228 | 0.2173 | 0.7056 | 0.0298 | predict.py market layer; no YouTube/news. 9 market-trap abstains |
| shipped (stack + trap, priced subset) | 697 | 0.6707 | 0.6083 | 0.2108 | 0.7273 | 0.0439 | same fights as market row |

Better-record is a picking rule (0/0.5/1); its log loss is not meaningful. Compare probability metrics to the market row when it exists.

![reliability diagram](reliability_valid.png)

## Logistic regression — largest standardized coefficients

Positive means: the bigger fighter1's edge in this differential, the likelier fighter1 wins (per the model).

| feature | coefficient |
|---|---|
| diff_ko_end_rate_l5 | -0.585 |
| diff_dec_end_rate_l5 | -0.565 |
| diff_losses | +0.435 |
| diff_sub_end_rate_l5 | -0.403 |
| diff_pre_ufc_fights | +0.370 |
| diff_style_age_wrestle | +0.358 |
| diff_avg_fight_min | +0.323 |
| diff_pre_ufc_wins | -0.307 |
| diff_strike_elo | +0.264 |
| diff_elo | +0.255 |
| diff_finish_involvement | +0.243 |
| diff_td15_l5 | +0.242 |
| diff_career_wins | +0.231 |
| diff_sub15_l5 | -0.223 |
| diff_career_n_fights | -0.204 |

## How the fight ends (method + round)

Both models are walk-forward and scored only where they apply: the method model on every decisive fight, the round model on finishes only (a decision has no round to predict). The method model answers how the winner wins (KO / submission / decision); fight-level KO/sub/dec is that split averaged across corners, which is what the scorecard grades. The round model answers a conditional question — given that this fighter finished by this method, which round? — so its opponent is the historical round split for the same method and the same fight length.

| method of victory (how the winner wins) | n | log loss | winner's method | fight KO/sub/dec |
|---|---|---|---|---|
| method model, shrunk (production, 75% model) | 1008 | 0.9825 | 51.2% | 49.7% |
| method model, unshrunk | 1008 | 0.9923 | 50.8% | 49.2% |
| base rate (division x scheduled rounds, recent era) | 1008 | 1.0300 | 48.5% | 48.5% |

| round of finish (1-5) | n | log loss | exact round | within 1 round |
|---|---|---|---|---|
| round model, shrunk (production, 45% model) | 530 | 1.0450 | 49.1% | 83.8% |
| round model, unshrunk | 530 | 1.0554 | 48.3% | 84.2% |
| base rate (method x scheduled rounds) | 530 | 1.0934 | 49.1% | 83.8% |

Uninformed reference: guessing uniformly over 3 methods costs 1.0986; over the 3 rounds of a standard fight, 1.0986. Read both tables with the base-rate row as the bar. Finish timing is close to a coin flip weighted by 'earlier is likelier', which is why the production model is shrunk toward that base rate rather than trusted outright.

---
Favorite baseline is ~65% accuracy / ~0.62 log loss on priced fights.