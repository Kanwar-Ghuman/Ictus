# Evaluation report — valid split

Generated 2026-12-08 06:41 UTC. Fights dated (2021-12-31, 2023-12-31]. Walk-forward windows: 2022-01-01->2022-06-30, 2022-07-01->2022-12-31, 2023-01-01->2023-06-30, 2023-07-01->2023-12-16

Verified artifact: calibration/blend through 2021-12-31; reusable GBM hyperparameters tuned through 2021-12-31; historical feature fingerprint `eefc83aefd38f2bff841079d5dbbaf872861b05c9a66bad54188bc4be81c0490`.

| model | n | accuracy | log loss | Brier | ROC AUC | ECE | note |
|---|---|---|---|---|---|---|---|
| coin flip | 1010 | 0.5000 | 0.6931 | 0.2500 | 0.5000 | 0.0208 |  |
| better record | 1010 | 0.5713 | 10.4166 | 0.4015 | 0.5794 | 0.3762 |  |
| higher Elo | 1010 | 0.5564 | 0.6806 | 0.2437 | 0.5908 | 0.0313 |  |
| market (vig-free favorite) | 697 | 0.6793 | 0.6035 | 0.2084 | 0.7344 | 0.0475 | priced fights only |
| logistic regression (walk-forward) | 1010 | 0.6168 | 0.6551 | 0.2318 | 0.6564 | 0.0508 |  |
| GBM (walk-forward, tuned) | 1010 | 0.6079 | 0.6493 | 0.2291 | 0.6642 | 0.0262 |  |
| GBM + isotonic (fit on train-era OOS) | 1010 | 0.6084 | 0.6521 | 0.2304 | 0.6622 | 0.0316 |  |
| LR+GBM blend (w=0.35, tuned on train-era OOS) | 1010 | 0.6129 | 0.6487 | 0.2289 | 0.6648 | 0.0334 |  |
| logistic regression (priced subset) | 697 | 0.6313 | 0.6513 | 0.2297 | 0.6658 | 0.0519 | same fights as market row |
| GBM + isotonic (priced subset) | 697 | 0.6133 | 0.6487 | 0.2289 | 0.6675 | 0.0349 | same fights as market row |
| LR+GBM blend (priced subset) | 697 | 0.6184 | 0.6448 | 0.2271 | 0.6713 | 0.0330 | same fights as market row |
| market-aware stack (a=1.02, b=0.19) | 697 | 0.6743 | 0.6016 | 0.2078 | 0.7342 | 0.0496 | IS the odds + residual skill — never 'beat the odds' |
| card policy v1 (skill_only) | 1010 | 0.6208 | 0.6436 | 0.2266 | 0.6738 | 0.0310 | 10 debut adjustments; historical odds and skill only; ties pick the first listed fighter |
| card policy v1 (skill_only) (priced subset) | 697 | 0.6298 | 0.6375 | 0.2237 | 0.6841 | 0.0321 | 10 debut adjustments; historical odds and skill only; ties pick the first listed fighter |

Better-record is a picking rule (0/0.5/1); its log loss is not meaningful. Compare probability metrics to the market row when it exists.

![reliability diagram](reliability_valid.png)

## Logistic regression — largest standardized coefficients

Positive means: the bigger fighter1's edge in this differential, the likelier fighter1 wins (per the model).

| feature | coefficient |
|---|---|
| diff_ko_end_rate_l5 | -0.621 |
| diff_dec_end_rate_l5 | -0.547 |
| diff_sub_end_rate_l5 | -0.441 |
| diff_losses | +0.436 |
| diff_avg_fight_min | +0.338 |
| diff_finish_involvement | +0.312 |
| diff_style_age_wrestle | +0.288 |
| diff_wins | -0.283 |
| diff_career_wins | +0.269 |
| diff_elo | +0.264 |
| diff_strike_elo | +0.239 |
| diff_career_n_fights | -0.239 |
| diff_td15_l5 | +0.232 |
| diff_sub15_l5 | -0.213 |
| diff_age | -0.196 |

## How the fight ends (method + round)

Both models are walk-forward and scored only where they apply: the method model on every decisive fight, the round model on finishes only (a decision has no round to predict). The method model answers how the winner wins (KO / submission / decision); fight-level KO/sub/dec is that split averaged across corners. The scorecard grades the method picked for the predicted winner. The round model answers a conditional question — given that this fighter finished by this method, which round? — so its opponent is the historical round split for the same method and the same fight length.

| method of victory (how the winner wins) | n | log loss | winner's method | fight KO/sub/dec |
|---|---|---|---|---|
| method model, shrunk (production, 75% model) | 1008 | 0.9801 | 50.6% | 50.2% |
| method model, unshrunk | 1008 | 0.9887 | 50.4% | 50.5% |
| base rate (division x scheduled rounds, recent era) | 1008 | 1.0300 | 48.5% | 48.5% |

| round of finish (1-5) | n | log loss | exact round | within 1 round |
|---|---|---|---|---|
| round model, shrunk (production, 45% model) | 530 | 1.0452 | 49.1% | 83.8% |
| round model, unshrunk | 530 | 1.0561 | 47.9% | 84.0% |
| base rate (method x scheduled rounds) | 530 | 1.0934 | 49.1% | 83.8% |

Uninformed reference: guessing uniformly over 3 methods costs 1.0986; over the 3 rounds of a standard fight, 1.0986. Read both tables with the base-rate row as the bar. Finish timing is close to a coin flip weighted by 'earlier is likelier', which is why the production model is shrunk toward that base rate rather than trusted outright.

---
Favorite baseline is ~65% accuracy / ~0.62 log loss on priced fights.