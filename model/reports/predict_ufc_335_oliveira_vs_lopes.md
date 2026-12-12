# UFC 335: Oliveira vs. Lopes — 2026-12-12

Point-in-time predictions from 8879 historical fights. Educational output — NOT betting advice; the backtest shows this model does not beat the market.

Name spellings resolved against ufcstats: Chris Gutiérrez -> Chris Gutierrez

Prediction mode: **skill_only**. Odds, ranking nudges and social sentiment do not change these probabilities.
Historical results available through 2026-12-05.

## Charles Oliveira vs. Diego Lopes — Lightweight
P(Charles Oliveira wins) = 0.580  ->  pick: Charles Oliveira (58%)
- research: Style: Charles Oliveira profiles as a grappler; Diego Lopes as a striker.
- research: Wrestling contrast: Charles Oliveira lands 2.2 takedowns/15 into Diego Lopes's 85% TDD.
- research: Form: Diego Lopes holds the pre-fight-expectation-adjusted form edge (mixed vs hot over the last 5).
- research: Style record: Charles Oliveira is 67% against strikers in the UFC.
- recent fights, Charles Oliveira: 2026-03-07 win vs Max Holloway (U-DEC); 2025-10-11 win vs Mateusz Gamrot (SUB); 2025-06-28 loss vs Ilia Topuria (KO/TKO)
- recent fights, Diego Lopes: 2026-06-14 win vs Steve Garcia (KO/TKO); 2026-01-31 loss vs Alexander Volkanovski (U-DEC); 2025-09-13 win vs Jean Silva (KO/TKO)
- independent model votes for Charles Oliveira: logistic 54.7%, calibrated GBM 59.8%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Charles Oliveira | Diego Lopes |
|---|---:|---:|
| Age | 37.15 | 31.95 |
| Reach (cm) | 187.96 | 182.88 |
| UFC fights | 37.00 | 10.00 |
| Days since UFC fight | 280.00 | 181.00 |
| Last 3: sig. strikes landed/min | 1.99 | 3.95 |
| Last 3: sig. strikes absorbed/min | 1.84 | 4.42 |
| Last 5: takedowns/15 min | 2.19 | 1.09 |
| Last 5: takedown defense (fraction) | 0.50 | 0.85 |
| Last 5: control-time fraction | 0.56 | 0.09 |
| Last 5: opponent pre-fight Elo | 1771.83 | 1780.09 |

- skill-only research model P(Charles Oliveira) = 0.580; vig-free market = 0.582 (gap -0.002). Market shown for comparison only.
- method: Charles Oliveira by KO 15% / sub 23% / dec 20%; Diego Lopes by KO 24% / sub 6% / dec 12%
- pick outcome: Charles Oliveira by submission, round 1 (method 23%; round given method 32%; exact outcome 7%)
- how it ends: finish 68% (R1 24% / R2 20% / R3 13% / R4 7% / R5 5%) vs. decision 32%
- likeliest endings: Charles Oliveira by decision (20%), Diego Lopes by decision (12%), Diego Lopes by KO/TKO, round 1 (9%)
- drivers (log-odds): diff_strike_elo +0.28, diff_elo +0.16, diff_age -0.15, diff_grapple_elo +0.08, diff_sig_acc_l5 +0.08

| ending | R1 | R2 | R3 | R4 | R5 | any round |
|---|---|---|---|---|---|---|
| Charles Oliveira by KO/TKO | 5.5% | 4.5% | 2.6% | 1.3% | 1.0% | **15.0%** |
| Charles Oliveira by submission | 7.4% | 6.9% | 4.8% | 2.7% | 1.7% | **23.4%** |
| Diego Lopes by KO/TKO | 9.3% | 7.1% | 4.0% | 2.1% | 1.7% | **24.3%** |
| Diego Lopes by submission | 1.9% | 1.6% | 1.1% | 0.6% | 0.4% | **5.7%** |
| decision (either fighter) | — | — | — | — | — | **31.6%** |

## Alex Pereira vs. Sergei Pavlovich — Heavyweight
P(Alex Pereira wins) = 0.403  ->  pick: Sergei Pavlovich (60%)
- research: Style: both profile as strikers — a same-look fight.
- research: Pace: Alex Pereira is the volume striker (4.9 vs 3.0 SLpM).
- research: Last fights: Alex Pereira lost last time out; Sergei Pavlovich won last time out.
- research: Style record: Alex Pereira is 75% against strikers in the UFC.
- recent fights, Alex Pereira: 2026-06-14 loss vs Ciryl Gane (KO/TKO); 2025-10-04 win vs Magomed Ankalaev (KO/TKO); 2025-03-08 loss vs Magomed Ankalaev (U-DEC)
- recent fights, Sergei Pavlovich: 2026-05-30 win vs Tallison Teixeira (KO/TKO); 2025-08-23 win vs Waldo Cortes Acosta (U-DEC); 2025-02-01 win vs Jairzinho Rozenstruik (U-DEC)
- independent model votes for Alex Pereira: logistic 40.4%, calibrated GBM 40.2%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Alex Pereira | Sergei Pavlovich |
|---|---:|---:|
| Age | 39.43 | 34.58 |
| Reach (cm) | 200.66 | 213.36 |
| UFC fights | 13.00 | 12.00 |
| Days since UFC fight | 181.00 | 196.00 |
| Last 3: sig. strikes landed/min | 3.54 | 3.03 |
| Last 3: sig. strikes absorbed/min | 4.64 | 2.02 |
| Last 5: takedowns/15 min | 0.00 | 0.64 |
| Last 5: takedown defense (fraction) | 1.00 | unavailable |
| Last 5: control-time fraction | 0.01 | 0.14 |
| Last 5: opponent pre-fight Elo | 1787.53 | 1684.78 |

- skill-only research model P(Alex Pereira) = 0.403; vig-free market = 0.382 (gap +0.020). Market shown for comparison only.
- method: Alex Pereira by KO 22% / sub 2% / dec 17%; Sergei Pavlovich by KO 38% / sub 4% / dec 18%
- pick outcome: Sergei Pavlovich by KO/TKO, round 1 (method 38%; round given method 55%; exact outcome 21%)
- how it ends: finish 65% (R1 35% / R2 20% / R3 10%) vs. decision 35%
- likeliest endings: Sergei Pavlovich by KO/TKO, round 1 (21%), Sergei Pavlovich by decision (18%), Alex Pereira by decision (17%)
- drivers (log-odds): diff_strike_elo +0.26, diff_pre_ufc_finish_loss_rate -0.24, diff_age -0.18, diff_opp_elo_l5 +0.17, diff_career_win_pct -0.10

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Alex Pereira by KO/TKO | 10.9% | 6.8% | 3.8% | **21.6%** |
| Alex Pereira by submission | 0.8% | 0.5% | 0.3% | **1.7%** |
| Sergei Pavlovich by KO/TKO | 20.8% | 11.6% | 5.2% | **37.6%** |
| Sergei Pavlovich by submission | 2.4% | 1.4% | 0.7% | **4.4%** |
| decision (either fighter) | — | — | — | **34.7%** |

## Brandon Moreno vs. Charles Johnson — Flyweight
P(Brandon Moreno wins) = 0.685  ->  pick: Brandon Moreno (69%)
- research: Style: both profile as strikers — a same-look fight.
- research: Form: Charles Johnson holds the pre-fight-expectation-adjusted form edge (mixed vs mixed over the last 5).
- research: Style record: Brandon Moreno is 62% against strikers in the UFC.
- research: Common opponents (1): Charles Johnson's record against them is better.
- recent fights, Brandon Moreno: 2026-09-12 win vs Joseph Morales (S-DEC); 2026-02-28 loss vs Lone'er Kavanagh (U-DEC); 2025-12-06 loss vs Tatsuro Taira (KO/TKO)
- recent fights, Charles Johnson: 2026-08-15 win vs Eduardo Chapolin (SUB); 2026-06-27 loss vs Asu Almabayev (SUB); 2026-03-14 win vs Bruno Silva (S-DEC)
- independent model votes for Brandon Moreno: logistic 74.3%, calibrated GBM 65.5%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Brandon Moreno | Charles Johnson |
|---|---:|---:|
| Age | 33.01 | 35.92 |
| Reach (cm) | 177.80 | 177.80 |
| UFC fights | 21.00 | 16.00 |
| Days since UFC fight | 91.00 | 119.00 |
| Last 3: sig. strikes landed/min | 3.27 | 4.28 |
| Last 3: sig. strikes absorbed/min | 4.14 | 3.89 |
| Last 5: takedowns/15 min | 0.46 | 0.28 |
| Last 5: takedown defense (fraction) | 0.82 | 0.65 |
| Last 5: control-time fraction | 0.12 | 0.02 |
| Last 5: opponent pre-fight Elo | 1598.50 | 1554.86 |

- skill-only research model P(Brandon Moreno) = 0.685; vig-free market = 0.680 (gap +0.005). Market shown for comparison only.
- method: Brandon Moreno by KO 13% / sub 11% / dec 45%; Charles Johnson by KO 8% / sub 2% / dec 21%
- pick outcome: Brandon Moreno by decision (45%)
- how it ends: finish 34% (R1 17% / R2 11% / R3 6%) vs. decision 66%
- likeliest endings: Brandon Moreno by decision (45%), Charles Johnson by decision (21%), Brandon Moreno by KO/TKO, round 1 (6%)
- drivers (log-odds): diff_age +0.18, diff_elo +0.11, diff_career_win_pct +0.10, diff_strike_elo -0.10, diff_opp_elo_l5 +0.10

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Brandon Moreno by KO/TKO | 6.3% | 4.2% | 2.4% | **12.9%** |
| Brandon Moreno by submission | 4.9% | 3.6% | 2.0% | **10.6%** |
| Charles Johnson by KO/TKO | 4.1% | 2.5% | 1.5% | **8.2%** |
| Charles Johnson by submission | 1.2% | 0.8% | 0.5% | **2.4%** |
| decision (either fighter) | — | — | — | **65.9%** |

## King Green vs. Jared Gordon — Catchweight (165 lb)
P(King Green wins) = 0.604  ->  pick: King Green (60%)
- research: Style: both profile as strikers — a same-look fight.
- research: Wrestling contrast: Jared Gordon lands 2.4 takedowns/15 into King Green's 25% TDD.
- research: Form: King Green holds the pre-fight-expectation-adjusted form edge (hot vs cold over the last 5).
- research: Style record: King Green is 47% against strikers in the UFC.
- research: Rematch: 1 previous meeting 1330 days ago.
- research: Common opponents (5): King Green's record against them is better.
- recent fights, King Green: 2026-10-03 loss vs Esteban Ribovics (KO/TKO); 2026-07-11 win vs Terrance McKinney (KO/TKO); 2026-05-09 win vs Jeremy Stephens (SUB)
- recent fights, Jared Gordon: 2026-11-14 loss vs Melquizael Costa (U-DEC); 2026-05-09 loss vs Jim Miller (SUB); 2025-09-13 loss vs Rafa Garcia (KO/TKO)
- independent model votes for King Green: logistic 71.0%, calibrated GBM 54.8%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | King Green | Jared Gordon |
|---|---:|---:|
| Age | 40.26 | 38.26 |
| Reach (cm) | 180.34 | 172.72 |
| UFC fights | 32.00 | 19.00 |
| Days since UFC fight | 70.00 | 28.00 |
| Last 3: sig. strikes landed/min | 9.44 | 2.97 |
| Last 3: sig. strikes absorbed/min | 6.32 | 4.98 |
| Last 5: takedowns/15 min | 1.95 | 2.42 |
| Last 5: takedown defense (fraction) | 0.25 | 0.33 |
| Last 5: control-time fraction | 0.12 | 0.28 |
| Last 5: opponent pre-fight Elo | 1531.74 | 1627.19 |

- skill-only research model P(King Green) = 0.604; vig-free market = 0.672 (gap -0.067). Market shown for comparison only.
- method: King Green by KO 20% / sub 15% / dec 25%; Jared Gordon by KO 13% / sub 5% / dec 22%
- pick outcome: King Green by decision (25%)
- how it ends: finish 53% (R1 28% / R2 17% / R3 8%) vs. decision 47%
- likeliest endings: King Green by decision (25%), Jared Gordon by decision (22%), King Green by KO/TKO, round 1 (10%)
- drivers (log-odds): diff_strike_elo +0.33, diff_opp_elo_l5 -0.13, diff_age -0.12, diff_elo +0.11, diff_grapple_elo -0.07

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| King Green by KO/TKO | 10.5% | 6.6% | 3.1% | **20.2%** |
| King Green by submission | 7.4% | 5.1% | 2.4% | **15.0%** |
| Jared Gordon by KO/TKO | 7.2% | 3.8% | 1.7% | **12.7%** |
| Jared Gordon by submission | 2.7% | 1.6% | 0.7% | **5.0%** |
| decision (either fighter) | — | — | — | **47.2%** |

## Damian Pinas vs. Christopher Ewert — Light Heavyweight
P(Damian Pinas wins) = 0.710  ->  pick: Damian Pinas (71%)
- CAUTION: no UFC history for Christopher Ewert (debut or misspelled name?) — prediction is weak. Pro record outside the UFC: 9-2-0.
- research: Last fights: Damian Pinas won last time out.
- recent fights, Damian Pinas: 2026-10-03 win vs Andrey Pulyaev (KO/TKO); 2026-07-11 win vs Cesar Almeida (KO/TKO); 2026-02-28 win vs Wes Schultz (KO/TKO)
- recent fights, Christopher Ewert: 2026-08-15 win vs Ricardo Chavez (KO/TKO); 2026-04-25 win vs Walter Luna (KO/TKO); 2026-03-13 loss vs Andrew Stewart (KO/TKO)
- independent model votes for Damian Pinas: logistic 70.7%, calibrated GBM 71.1%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Damian Pinas | Christopher Ewert |
|---|---:|---:|
| Age | 24.75 | unavailable |
| Reach (cm) | 200.66 | unavailable |
| UFC fights | 3.00 | 0.00 |
| Days since UFC fight | 70.00 | unavailable |
| Last 3: sig. strikes landed/min | 5.30 | unavailable |
| Last 3: sig. strikes absorbed/min | 5.19 | unavailable |
| Last 5: takedowns/15 min | 0.00 | unavailable |
| Last 5: takedown defense (fraction) | 0.86 | unavailable |
| Last 5: control-time fraction | 0.11 | unavailable |
| Last 5: opponent pre-fight Elo | 1491.46 | unavailable |

- skill-only research model P(Damian Pinas) = 0.710; vig-free market = 0.887 (gap -0.177). Market shown for comparison only.
- method: Damian Pinas by KO 49% / sub 9% / dec 13%; Christopher Ewert by KO 17% / sub 2% / dec 10%
- pick outcome: Damian Pinas by KO/TKO, round 1 (method 49%; round given method 67%; exact outcome 33%)
- how it ends: finish 77% (R1 52% / R2 18% / R3 7%) vs. decision 23%
- likeliest endings: Damian Pinas by KO/TKO, round 1 (33%), Damian Pinas by decision (13%), Christopher Ewert by KO/TKO, round 1 (12%)
- drivers (log-odds): f1_reach_cm +0.35, diff_height_cm -0.35, f2_reach_cm +0.24, diff_elo +0.13, f1_age +0.12

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Damian Pinas by KO/TKO | 32.9% | 11.3% | 4.6% | **48.7%** |
| Damian Pinas by submission | 6.0% | 2.2% | 0.9% | **9.2%** |
| Christopher Ewert by KO/TKO | 11.5% | 4.1% | 1.6% | **17.2%** |
| Christopher Ewert by submission | 1.4% | 0.5% | 0.2% | **2.2%** |
| decision (either fighter) | — | — | — | **22.7%** |

## Kyler Phillips vs. Ethyn Ewing — Bantamweight
P(Kyler Phillips wins) = 0.468  ->  pick: Ethyn Ewing (53%; close fight)
- research: Style: both profile as strikers — a same-look fight.
- research: Wrestling contrast: Kyler Phillips lands 2.4 takedowns/15 into Ethyn Ewing's 100% TDD.
- research: Form: Ethyn Ewing holds the pre-fight-expectation-adjusted form edge (mixed vs hot over the last 5).
- research: Style record: Kyler Phillips is 50% against strikers in the UFC.
- recent fights, Kyler Phillips: 2026-04-18 loss vs Charles Jourdain (U-DEC); 2025-07-19 loss vs Vinicius Oliveira (U-DEC); 2024-10-19 loss vs Rob Font (U-DEC)
- recent fights, Ethyn Ewing: 2026-04-04 win vs Rafael Estevam (KO/TKO); 2025-11-15 win vs Malcolm Wellmaker (U-DEC); 2025-11-07 win vs Billy Brand (KO/TKO)
- independent model votes for Kyler Phillips: logistic 48.1%, calibrated GBM 46.1%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Kyler Phillips | Ethyn Ewing |
|---|---:|---:|
| Age | 31.50 | 28.82 |
| Reach (cm) | 182.88 | unavailable |
| UFC fights | 10.00 | 2.00 |
| Days since UFC fight | 238.00 | 252.00 |
| Last 3: sig. strikes landed/min | 2.73 | 7.44 |
| Last 3: sig. strikes absorbed/min | 4.78 | 4.53 |
| Last 5: takedowns/15 min | 2.40 | 1.68 |
| Last 5: takedown defense (fraction) | 0.79 | 1.00 |
| Last 5: control-time fraction | 0.17 | 0.06 |
| Last 5: opponent pre-fight Elo | 1614.91 | 1590.63 |

- skill-only research model P(Kyler Phillips) = 0.468; vig-free market = 0.289 (gap +0.180). Market shown for comparison only.
- method: Kyler Phillips by KO 10% / sub 4% / dec 32%; Ethyn Ewing by KO 17% / sub 4% / dec 32%
- pick outcome: Ethyn Ewing by decision (32%)
- how it ends: finish 36% (R1 17% / R2 11% / R3 7%) vs. decision 64%
- likeliest endings: Kyler Phillips by decision (32%), Ethyn Ewing by decision (32%), Ethyn Ewing by KO/TKO, round 1 (9%)
- drivers (log-odds): f1_reach_cm +0.29, diff_height_cm -0.28, f2_reach_cm +0.22, diff_strike_elo +0.13, diff_age -0.12

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Kyler Phillips by KO/TKO | 4.7% | 3.2% | 2.3% | **10.1%** |
| Kyler Phillips by submission | 2.0% | 1.4% | 1.0% | **4.4%** |
| Ethyn Ewing by KO/TKO | 8.9% | 5.1% | 3.3% | **17.3%** |
| Ethyn Ewing by submission | 1.8% | 1.1% | 0.7% | **3.7%** |
| decision (either fighter) | — | — | — | **64.5%** |

## Chase Hooper vs. Chris Padilla — Lightweight
P(Chase Hooper wins) = 0.598  ->  pick: Chase Hooper (60%)
- research: Style: Chase Hooper profiles as a wrestler; Chris Padilla as a striker.
- research: Wrestling contrast: Chase Hooper lands 6.2 takedowns/15 into Chris Padilla's 83% TDD.
- research: Form: Chris Padilla holds the pre-fight-expectation-adjusted form edge (mixed vs hot over the last 5).
- research: Style record: Chase Hooper is 62% against strikers in the UFC.
- recent fights, Chase Hooper: 2026-07-18 win vs Mitch Ramirez (SUB); 2026-03-28 loss vs Lance Gibson Jr. (KO/TKO); 2025-08-16 loss vs Alexander Hernandez (KO/TKO)
- recent fights, Chris Padilla: 2026-08-22 win vs Nasrat Haqparast (SUB); 2026-04-11 draw vs MarQuel Mederos (M-DEC); 2025-11-08 win vs Ismael Bonfim (KO/TKO)
- independent model votes for Chase Hooper: logistic 70.9%, calibrated GBM 53.9%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Chase Hooper | Chris Padilla |
|---|---:|---:|
| Age | 27.25 | 31.24 |
| Reach (cm) | 187.96 | 187.96 |
| UFC fights | 14.00 | 6.00 |
| Days since UFC fight | 147.00 | 112.00 |
| Last 3: sig. strikes landed/min | 3.35 | 8.51 |
| Last 3: sig. strikes absorbed/min | 3.05 | 5.70 |
| Last 5: takedowns/15 min | 6.24 | 0.47 |
| Last 5: takedown defense (fraction) | 0.50 | 0.83 |
| Last 5: control-time fraction | 0.48 | 0.16 |
| Last 5: opponent pre-fight Elo | 1524.65 | 1551.78 |

- skill-only research model P(Chase Hooper) = 0.598; vig-free market = 0.383 (gap +0.215). Market shown for comparison only.
- method: Chase Hooper by KO 18% / sub 17% / dec 25%; Chris Padilla by KO 14% / sub 5% / dec 21%
- pick outcome: Chase Hooper by decision (25%)
- how it ends: finish 55% (R1 28% / R2 18% / R3 9%) vs. decision 45%
- likeliest endings: Chase Hooper by decision (25%), Chris Padilla by decision (21%), Chase Hooper by KO/TKO, round 1 (9%)
- drivers (log-odds): diff_age +0.20, diff_strike_elo -0.15, diff_sapm_l5 +0.10, diff_td15_l5 +0.09, diff_elo -0.09

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Chase Hooper by KO/TKO | 9.1% | 5.7% | 2.9% | **17.7%** |
| Chase Hooper by submission | 8.4% | 5.9% | 3.1% | **17.4%** |
| Chris Padilla by KO/TKO | 7.5% | 4.6% | 2.2% | **14.3%** |
| Chris Padilla by submission | 2.5% | 1.7% | 0.8% | **5.1%** |
| decision (either fighter) | — | — | — | **45.5%** |

## Chris Gutierrez vs. Cody Haddon — Bantamweight
P(Chris Gutierrez wins) = 0.380  ->  pick: Cody Haddon (62%)
- research: Style: both profile as strikers — a same-look fight.
- research: Wrestling contrast: Cody Haddon lands 2.7 takedowns/15 into Chris Gutierrez's 57% TDD.
- research: Form: Cody Haddon holds the pre-fight-expectation-adjusted form edge (mixed vs hot over the last 5).
- research: Style record: Chris Gutierrez is 67% against strikers in the UFC.
- recent fights, Chris Gutierrez: 2025-10-04 loss vs Farid Basharat (U-DEC); 2025-04-26 win vs John Castaneda (S-DEC); 2024-08-10 win vs Quang Le (U-DEC)
- recent fights, Cody Haddon: 2026-05-30 win vs Aoriqileng (KO/TKO); 2024-10-12 win vs Dan Argueta (U-DEC); 2024-08-20 win vs Billy Brand (SUB)
- independent model votes for Chris Gutierrez: logistic 44.3%, calibrated GBM 34.5%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Chris Gutierrez | Cody Haddon |
|---|---:|---:|
| Age | 35.64 | 28.26 |
| Reach (cm) | 170.18 | 175.26 |
| UFC fights | 15.00 | 2.00 |
| Days since UFC fight | 434.00 | 196.00 |
| Last 3: sig. strikes landed/min | 3.02 | 8.88 |
| Last 3: sig. strikes absorbed/min | 2.18 | 2.70 |
| Last 5: takedowns/15 min | 0.18 | 2.70 |
| Last 5: takedown defense (fraction) | 0.57 | 0.83 |
| Last 5: control-time fraction | 0.02 | 0.32 |
| Last 5: opponent pre-fight Elo | 1607.97 | 1490.95 |

- skill-only research model P(Chris Gutierrez) = 0.380; vig-free market = 0.253 (gap +0.127). Market shown for comparison only.
- method: Chris Gutierrez by KO 9% / sub 5% / dec 23%; Cody Haddon by KO 13% / sub 5% / dec 44%
- pick outcome: Cody Haddon by decision (44%)
- how it ends: finish 32% (R1 16% / R2 10% / R3 6%) vs. decision 68%
- likeliest endings: Cody Haddon by decision (44%), Chris Gutierrez by decision (23%), Cody Haddon by KO/TKO, round 1 (7%)
- drivers (log-odds): diff_strike_elo +0.26, diff_age -0.19, diff_opp_elo_l5 +0.12, diff_career_win_pct -0.09, diff_grapple_elo -0.08

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Chris Gutierrez by KO/TKO | 4.6% | 3.1% | 1.8% | **9.5%** |
| Chris Gutierrez by submission | 2.3% | 1.7% | 1.0% | **5.1%** |
| Cody Haddon by KO/TKO | 6.5% | 3.9% | 2.1% | **12.6%** |
| Cody Haddon by submission | 2.4% | 1.6% | 0.9% | **5.0%** |
| decision (either fighter) | — | — | — | **67.9%** |

## Quentin Pasley vs. Junior Tafa — Catchweight (222 lb)
P(Quentin Pasley wins) = 0.745  ->  pick: Quentin Pasley (75%)
- CAUTION: no UFC history for Quentin Pasley (debut or misspelled name?) — prediction is weak. Pro record outside the UFC: 3-0-0.
- context: debut: skill 42% and the market 75% pick different fighters — using the market
- research: Last fights: Junior Tafa lost last time out.
- recent fights, Quentin Pasley: 2025-08-09 win vs Jerell Nettles (KO/TKO); 2025-03-22 win vs Reylan Gracie (KO/TKO); 2023-10-20 win vs Turner Williams (KO/TKO)
- recent fights, Junior Tafa: 2026-06-06 loss vs Iwo Baraniewski (KO/TKO); 2026-05-02 win vs Kevin Christian (KO/TKO); 2026-01-31 loss vs Billy Elekana (SUB)
- independent model votes for Quentin Pasley: logistic 48.0%, calibrated GBM 39.0%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Quentin Pasley | Junior Tafa |
|---|---:|---:|
| Age | unavailable | 30.22 |
| Reach (cm) | unavailable | 190.50 |
| UFC fights | 0.00 | 9.00 |
| Days since UFC fight | unavailable | 189.00 |
| Last 3: sig. strikes landed/min | unavailable | 4.75 |
| Last 3: sig. strikes absorbed/min | unavailable | 3.46 |
| Last 5: takedowns/15 min | unavailable | 0.00 |
| Last 5: takedown defense (fraction) | unavailable | 0.72 |
| Last 5: control-time fraction | unavailable | 0.03 |
| Last 5: opponent pre-fight Elo | unavailable | 1499.99 |

- skill-only research model P(Quentin Pasley) = 0.422; vig-free market = 0.745 (gap -0.324). Market shown for comparison only.
- method: Quentin Pasley by KO 43% / sub 13% / dec 19%; Junior Tafa by KO 16% / sub 3% / dec 7%
- pick outcome: Quentin Pasley by KO/TKO, round 1 (method 43%; round given method 65%; exact outcome 28%)
- how it ends: finish 74% (R1 47% / R2 19% / R3 8%) vs. decision 26%
- likeliest endings: Quentin Pasley by KO/TKO, round 1 (28%), Quentin Pasley by decision (19%), Quentin Pasley by KO/TKO, round 2 (11%)
- drivers (log-odds): f1_reach_cm -0.27, diff_height_cm +0.27, f2_reach_cm -0.20, diff_strike_elo -0.15, diff_reach_cm -0.12

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Quentin Pasley by KO/TKO | 27.5% | 10.8% | 4.3% | **42.6%** |
| Quentin Pasley by submission | 8.1% | 3.4% | 1.4% | **12.9%** |
| Junior Tafa by KO/TKO | 9.7% | 4.4% | 1.8% | **15.9%** |
| Junior Tafa by submission | 1.5% | 0.7% | 0.3% | **2.5%** |
| decision (either fighter) | — | — | — | **26.1%** |

## Jacqueline Cavalcanti vs. Michelle Montague — Women's Bantamweight
P(Jacqueline Cavalcanti wins) = 0.569  ->  pick: Jacqueline Cavalcanti (57%; close fight)
- research: Style: Jacqueline Cavalcanti profiles as a striker; Michelle Montague as a wrestler.
- research: Wrestling contrast: Michelle Montague lands 3.5 takedowns/15 into Jacqueline Cavalcanti's 84% TDD.
- research: Form: Michelle Montague holds the pre-fight-expectation-adjusted form edge (hot vs hot over the last 5).
- research: Common opponents: 1 shared names on the record.
- recent fights, Jacqueline Cavalcanti: 2026-05-16 loss vs Ketlen Vieira (U-DEC); 2025-11-08 win vs Mayra Bueno Silva (U-DEC); 2025-02-15 win vs Julia Avila (U-DEC)
- recent fights, Michelle Montague: 2026-04-25 win vs Mayra Bueno Silva (U-DEC); 2025-09-27 win vs Luana Carolina (U-DEC); 2024-08-16 win vs Marilia Morais (SUB)
- independent model votes for Jacqueline Cavalcanti: logistic 51.5%, calibrated GBM 59.8%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Jacqueline Cavalcanti | Michelle Montague |
|---|---:|---:|
| Age | 29.29 | 33.05 |
| Reach (cm) | 177.80 | 172.72 |
| UFC fights | 6.00 | 2.00 |
| Days since UFC fight | 210.00 | 231.00 |
| Last 3: sig. strikes landed/min | 4.58 | 2.77 |
| Last 3: sig. strikes absorbed/min | 2.73 | 2.47 |
| Last 5: takedowns/15 min | 0.00 | 3.50 |
| Last 5: takedown defense (fraction) | 0.84 | unavailable |
| Last 5: control-time fraction | 0.03 | 0.70 |
| Last 5: opponent pre-fight Elo | 1556.80 | 1529.21 |

- skill-only research model P(Jacqueline Cavalcanti) = 0.569; vig-free market = 0.407 (gap +0.162). Market shown for comparison only.
- method: Jacqueline Cavalcanti by KO 19% / sub 5% / dec 33%; Michelle Montague by KO 7% / sub 10% / dec 26%
- pick outcome: Jacqueline Cavalcanti by decision (33%)
- how it ends: finish 41% (R1 20% / R2 13% / R3 8%) vs. decision 59%
- likeliest endings: Jacqueline Cavalcanti by decision (33%), Michelle Montague by decision (26%), Jacqueline Cavalcanti by KO/TKO, round 1 (10%)
- drivers (log-odds): diff_strike_elo +0.36, diff_age +0.17, diff_td15_l5 -0.10, diff_opp_elo_l5 +0.10, diff_grapple_elo -0.10

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Jacqueline Cavalcanti by KO/TKO | 9.7% | 6.2% | 3.3% | **19.2%** |
| Jacqueline Cavalcanti by submission | 2.5% | 1.8% | 1.0% | **5.2%** |
| Michelle Montague by KO/TKO | 3.3% | 2.0% | 1.2% | **6.5%** |
| Michelle Montague by submission | 5.0% | 3.4% | 2.0% | **10.4%** |
| decision (either fighter) | — | — | — | **58.7%** |

## Malcolm Wellmaker vs. John Yannis — Featherweight
P(Malcolm Wellmaker wins) = 0.417  ->  pick: John Yannis (58%)
- research: Style: both profile as strikers — a same-look fight.
- research: Last fights: Malcolm Wellmaker lost last time out; John Yannis lost last time out.
- research: Style record: Malcolm Wellmaker is 100% against strikers in the UFC.
- recent fights, Malcolm Wellmaker: 2026-10-10 loss vs Otari Tanzilovi (KO/TKO); 2026-05-16 loss vs Juan Diaz (SUB); 2025-11-15 loss vs Ethyn Ewing (U-DEC)
- recent fights, John Yannis: 2026-06-06 loss vs Marcus McGhee (U-DEC); 2026-04-18 win vs Jamie Siraj (KO/TKO); 2025-08-02 loss vs Austin Bashi (SUB)
- independent model votes for Malcolm Wellmaker: logistic 44.7%, calibrated GBM 40.2%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Malcolm Wellmaker | John Yannis |
|---|---:|---:|
| Age | 32.52 | 32.43 |
| Reach (cm) | 180.34 | 177.80 |
| UFC fights | 5.00 | 3.00 |
| Days since UFC fight | 63.00 | 189.00 |
| Last 3: sig. strikes landed/min | 3.43 | 3.56 |
| Last 3: sig. strikes absorbed/min | 4.28 | 4.07 |
| Last 5: takedowns/15 min | 0.00 | 0.00 |
| Last 5: takedown defense (fraction) | 0.44 | 0.80 |
| Last 5: control-time fraction | 0.05 | 0.01 |
| Last 5: opponent pre-fight Elo | 1481.27 | 1530.01 |

- skill-only research model P(Malcolm Wellmaker) = 0.417; vig-free market = 0.592 (gap -0.175). Market shown for comparison only.
- method: Malcolm Wellmaker by KO 17% / sub 4% / dec 21%; John Yannis by KO 27% / sub 4% / dec 27%
- pick outcome: John Yannis by decision (27%)
- how it ends: finish 52% (R1 29% / R2 16% / R3 7%) vs. decision 48%
- likeliest endings: John Yannis by decision (27%), Malcolm Wellmaker by decision (21%), John Yannis by KO/TKO, round 1 (15%)
- drivers (log-odds): diff_elo -0.09, diff_career_win_pct +0.07, diff_opp_elo_l5 -0.07, diff_td_def_l5 -0.07, diff_strike_elo -0.06

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Malcolm Wellmaker by KO/TKO | 9.8% | 5.0% | 2.2% | **17.0%** |
| Malcolm Wellmaker by submission | 2.1% | 1.2% | 0.6% | **3.8%** |
| John Yannis by KO/TKO | 15.1% | 8.2% | 3.6% | **26.8%** |
| John Yannis by submission | 2.3% | 1.3% | 0.6% | **4.2%** |
| decision (either fighter) | — | — | — | **48.1%** |

## Angela Hill vs. Shanelle Dyer — Women's Strawweight
P(Angela Hill wins) = 0.237  ->  pick: Shanelle Dyer (76%)
- research: Style: Angela Hill profiles as a striker; Shanelle Dyer as a wrestler.
- research: Pace: Shanelle Dyer is the volume striker (10.3 vs 5.9 SLpM).
- research: Form: Shanelle Dyer holds the pre-fight-expectation-adjusted form edge (mixed vs hot over the last 5).
- research: Style record: Angela Hill is 33% against wrestlers in the UFC.
- recent fights, Angela Hill: 2026-05-30 win vs Xiong Jingnan (U-DEC); 2025-11-15 loss vs Fatima Kline (U-DEC); 2025-08-09 loss vs Iasmin Lucindo (U-DEC)
- recent fights, Shanelle Dyer: 2026-08-22 win vs Elise Reed (KO/TKO); 2026-03-21 win vs Ravena Oliveira (KO/TKO); 2025-09-09 loss vs Carol Foro (DEC)
- independent model votes for Angela Hill: logistic 16.3%, calibrated GBM 27.7%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Angela Hill | Shanelle Dyer |
|---|---:|---:|
| Age | 41.91 | 25.64 |
| Reach (cm) | 162.56 | 165.10 |
| UFC fights | 30.00 | 2.00 |
| Days since UFC fight | 196.00 | 112.00 |
| Last 3: sig. strikes landed/min | 5.38 | 10.29 |
| Last 3: sig. strikes absorbed/min | 5.67 | 4.17 |
| Last 5: takedowns/15 min | 0.60 | 1.67 |
| Last 5: takedown defense (fraction) | 0.50 | 1.00 |
| Last 5: control-time fraction | 0.11 | 0.11 |
| Last 5: opponent pre-fight Elo | 1562.54 | 1454.22 |

- skill-only research model P(Angela Hill) = 0.237; vig-free market = 0.288 (gap -0.051). Market shown for comparison only.
- method: Angela Hill by KO 4% / sub 5% / dec 15%; Shanelle Dyer by KO 14% / sub 5% / dec 57%
- pick outcome: Shanelle Dyer by decision (57%)
- how it ends: finish 27% (R1 13% / R2 8% / R3 6%) vs. decision 73%
- likeliest endings: Shanelle Dyer by decision (57%), Angela Hill by decision (15%), Shanelle Dyer by KO/TKO, round 1 (7%)
- drivers (log-odds): diff_age -0.32, diff_strike_elo -0.14, diff_opp_elo_l5 +0.11, f2_age -0.10, diff_career_win_pct -0.09

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Angela Hill by KO/TKO | 1.7% | 1.1% | 0.8% | **3.6%** |
| Angela Hill by submission | 2.1% | 1.5% | 1.0% | **4.6%** |
| Shanelle Dyer by KO/TKO | 6.9% | 4.1% | 3.1% | **14.1%** |
| Shanelle Dyer by submission | 2.4% | 1.6% | 1.2% | **5.1%** |
| decision (either fighter) | — | — | — | **72.5%** |

## Roque Conceição Jr. vs. Nilson Rojas — Flyweight
P(Roque Conceição Jr. wins) = 0.655  ->  pick: Roque Conceição Jr. (66%)
- CAUTION: no UFC history for Roque Conceição Jr. (debut or misspelled name?) — prediction is weak.
- context: debut: skill 45% and the market 66% pick different fighters — using the market
- research: Last fights: Nilson Rojas lost last time out.
- recent fights, Nilson Rojas: 2026-08-29 loss vs Bilal Hasan (KO/TKO); 2026-07-22 win vs Gonzalo Hanampa (DEC); 2025-08-21 win vs Wallafy de Paulo (KO/TKO)
- independent model votes for Roque Conceição Jr.: logistic 53.6%, calibrated GBM 40.2%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Roque Conceição Jr. | Nilson Rojas |
|---|---:|---:|
| Age | unavailable | 27.64 |
| Reach (cm) | unavailable | unavailable |
| UFC fights | 0.00 | 1.00 |
| Days since UFC fight | unavailable | 105.00 |
| Last 3: sig. strikes landed/min | unavailable | 4.42 |
| Last 3: sig. strikes absorbed/min | unavailable | 7.10 |
| Last 5: takedowns/15 min | unavailable | 0.00 |
| Last 5: takedown defense (fraction) | unavailable | 0.00 |
| Last 5: control-time fraction | unavailable | 0.01 |
| Last 5: opponent pre-fight Elo | unavailable | 1500.00 |

- skill-only research model P(Roque Conceição Jr.) = 0.449; vig-free market = 0.655 (gap -0.207). Market shown for comparison only.
- method: Roque Conceição Jr. by KO 31% / sub 12% / dec 22%; Nilson Rojas by KO 18% / sub 4% / dec 12%
- pick outcome: Roque Conceição Jr. by KO/TKO, round 1 (method 31%; round given method 61%; exact outcome 19%)
- how it ends: finish 66% (R1 40% / R2 18% / R3 8%) vs. decision 34%
- likeliest endings: Roque Conceição Jr. by decision (22%), Roque Conceição Jr. by KO/TKO, round 1 (19%), Nilson Rojas by decision (12%)
- drivers (log-odds): f1_age -0.17, diff_strike_elo +0.15, f2_age -0.10, f1_age_past_prime -0.07, diff_elo +0.07

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Roque Conceição Jr. by KO/TKO | 19.3% | 8.5% | 3.7% | **31.5%** |
| Roque Conceição Jr. by submission | 7.4% | 3.5% | 1.6% | **12.5%** |
| Nilson Rojas by KO/TKO | 11.0% | 5.0% | 2.2% | **18.1%** |
| Nilson Rojas by submission | 2.2% | 1.1% | 0.5% | **3.8%** |
| decision (either fighter) | — | — | — | **34.1%** |

---
*Simulation/educational project. No betting advice. The market knows more than this model.*