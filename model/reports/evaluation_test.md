# Evaluation report — test split

Generated 2026-12-08 06:42 UTC. Fights dated (2023-12-31, 9999-12-31]. Walk-forward windows: 2024-01-01->2024-06-30, 2024-07-01->2024-12-31, 2025-01-01->2025-06-30, 2025-07-01->2025-12-31, 2026-01-01->2026-06-30, 2026-07-01->2026-11-21

Verified artifact: calibration/blend through 2021-12-31; reusable GBM hyperparameters tuned through 2021-12-31; historical feature fingerprint `eefc83aefd38f2bff841079d5dbbaf872861b05c9a66bad54188bc4be81c0490`.

| model | n | accuracy | log loss | Brier | ROC AUC | ECE | note |
|---|---|---|---|---|---|---|---|
| coin flip | 1540 | 0.5000 | 0.6931 | 0.2500 | 0.5000 | 0.0013 |  |
| better record | 1540 | 0.5821 | 10.0887 | 0.3901 | 0.5912 | 0.3679 |  |
| higher Elo | 1540 | 0.5584 | 0.6824 | 0.2446 | 0.5892 | 0.0316 |  |
| market (vig-free favorite) | - | - | - | - | - | - | no fights to score (priced fights only) |
| logistic regression (walk-forward) | 1540 | 0.6578 | 0.6304 | 0.2197 | 0.7040 | 0.0376 |  |
| GBM (walk-forward, tuned) | 1540 | 0.6464 | 0.6383 | 0.2234 | 0.6915 | 0.0310 |  |
| GBM + isotonic (fit on train-era OOS) | 1540 | 0.6471 | 0.6384 | 0.2234 | 0.6894 | 0.0282 |  |
| LR+GBM blend (w=0.35, tuned on train-era OOS) | 1540 | 0.6497 | 0.6304 | 0.2198 | 0.7038 | 0.0249 |  |
| card policy v1 (skill_only) | 1540 | 0.6500 | 0.6304 | 0.2198 | 0.7038 | 0.0249 | 0 debut adjustments; historical odds and skill only; ties pick the first listed fighter |

Better-record is a picking rule (0/0.5/1); its log loss is not meaningful. Compare probability metrics to the market row when it exists.

![reliability diagram](reliability_test.png)

## Logistic regression — largest standardized coefficients

Positive means: the bigger fighter1's edge in this differential, the likelier fighter1 wins (per the model).

| feature | coefficient |
|---|---|
| diff_ko_end_rate_l5 | -0.533 |
| diff_dec_end_rate_l5 | -0.476 |
| diff_losses | +0.461 |
| diff_pre_ufc_sub_rate | +0.450 |
| diff_pre_ufc_ko_rate | +0.420 |
| diff_sub_end_rate_l5 | -0.375 |
| diff_avg_fight_min | +0.345 |
| diff_wins | -0.326 |
| diff_career_wins | +0.321 |
| diff_pre_ufc_finish_rate | -0.312 |
| diff_elo | +0.307 |
| diff_style_age_wrestle | +0.286 |
| diff_career_n_fights | -0.259 |
| diff_finish_involvement | +0.238 |
| diff_td15_l5 | +0.233 |

## How the fight ends (method + round)

Both models are walk-forward and scored only where they apply: the method model on every decisive fight, the round model on finishes only (a decision has no round to predict). The method model answers how the winner wins (KO / submission / decision); fight-level KO/sub/dec is that split averaged across corners. The scorecard grades the method picked for the predicted winner. The round model answers a conditional question — given that this fighter finished by this method, which round? — so its opponent is the historical round split for the same method and the same fight length.

| method of victory (how the winner wins) | n | log loss | winner's method | fight KO/sub/dec |
|---|---|---|---|---|
| method model, shrunk (production, 75% model) | 1537 | 0.9221 | 55.6% | 53.2% |
| method model, unshrunk | 1537 | 0.9199 | 55.2% | 53.9% |
| base rate (division x scheduled rounds, recent era) | 1537 | 0.9986 | 51.1% | 50.9% |

| round of finish (1-5) | n | log loss | exact round | within 1 round |
|---|---|---|---|---|
| round model, shrunk (production, 45% model) | 783 | 1.0308 | 51.9% | 81.2% |
| round model, unshrunk | 783 | 1.0291 | 51.7% | 81.9% |
| base rate (method x scheduled rounds) | 783 | 1.0439 | 51.9% | 81.5% |

Uninformed reference: guessing uniformly over 3 methods costs 1.0986; over the 3 rounds of a standard fight, 1.0986. Read both tables with the base-rate row as the bar. Finish timing is close to a coin flip weighted by 'earlier is likelier', which is why the production model is shrunk toward that base rate rather than trusted outright.

---
Favorite baseline is ~65% accuracy / ~0.62 log loss on priced fights.