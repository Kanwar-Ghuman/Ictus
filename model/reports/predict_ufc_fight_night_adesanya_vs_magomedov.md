# UFC Fight Night: Adesanya vs. Kopylov — 2026-12-05

Point-in-time predictions from 8857 historical fights. Educational output — NOT betting advice; the backtest shows this model does not beat the market.

Prediction mode: **skill_only**. Odds, ranking nudges and social sentiment do not change these probabilities.
Historical results available through 2026-11-21.

## Israel Adesanya vs. Roman Kopylov — Middleweight
P(Israel Adesanya wins) = 0.594  ->  pick: Israel Adesanya (59%)
- research: Style: both profile as strikers — a same-look fight.
- research: Form: Roman Kopylov holds the pre-fight-expectation-adjusted form edge (cold vs hot over the last 5).
- research: Style record: Israel Adesanya is 68% against strikers in the UFC.
- research: Common opponents (1): Israel Adesanya's record against them is better.
- recent fights, Israel Adesanya: 2026-03-28 loss vs Joe Pyfer (KO/TKO); 2025-02-01 loss vs Nassourdine Imavov (KO/TKO); 2024-08-17 loss vs Dricus Du Plessis (SUB)
- recent fights, Roman Kopylov: 2026-10-03 win vs Ateba Gautier (KO/TKO); 2026-05-09 win vs Marco Tulio (U-DEC); 2025-11-15 loss vs Gregory Rodrigues (U-DEC)
- independent model votes for Israel Adesanya: logistic 67.0%, calibrated GBM 56.8%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Israel Adesanya | Roman Kopylov |
|---|---:|---:|
| Age | 37.37 | 35.59 |
| Reach (cm) | 203.20 | 190.50 |
| UFC fights | 19.00 | 13.00 |
| Days since UFC fight | 252.00 | 63.00 |
| Last 3: sig. strikes landed/min | 4.94 | 3.98 |
| Last 3: sig. strikes absorbed/min | 4.22 | 4.79 |
| Last 5: takedowns/15 min | 0.00 | 0.95 |
| Last 5: takedown defense (fraction) | 0.70 | 1.00 |
| Last 5: control-time fraction | 0.00 | 0.06 |
| Last 5: opponent pre-fight Elo | 1748.02 | 1621.05 |

- skill-only research model P(Israel Adesanya) = 0.594; vig-free market = 0.592 (gap +0.002). Market shown for comparison only.
- method: Israel Adesanya by KO 21% / sub 4% / dec 35%; Roman Kopylov by KO 24% / sub 3% / dec 13%
- pick outcome: Israel Adesanya by decision (35%)
- how it ends: finish 52% (R1 18% / R2 15% / R3 9% / R4 5% / R5 5%) vs. decision 48%
- likeliest endings: Israel Adesanya by decision (35%), Roman Kopylov by decision (13%), Roman Kopylov by KO/TKO, round 1 (9%)
- drivers (log-odds): diff_strike_elo +0.37, diff_opp_elo_l5 +0.15, diff_age -0.12, diff_grapple_elo -0.11, diff_age_past_prime -0.09

| ending | R1 | R2 | R3 | R4 | R5 | any round |
|---|---|---|---|---|---|---|
| Israel Adesanya by KO/TKO | 7.2% | 5.9% | 3.6% | 2.0% | 1.9% | **20.5%** |
| Israel Adesanya by submission | 1.1% | 1.0% | 0.8% | 0.5% | 0.4% | **3.7%** |
| Roman Kopylov by KO/TKO | 8.8% | 6.8% | 4.2% | 2.3% | 2.1% | **24.1%** |
| Roman Kopylov by submission | 1.0% | 0.9% | 0.6% | 0.4% | 0.3% | **3.2%** |
| decision (either fighter) | — | — | — | — | — | **48.5%** |

## Ian Machado Garry vs. Yaroslav Amosov — Welterweight
P(Ian Machado Garry wins) = 0.567  ->  pick: Ian Machado Garry (57%; close fight)
- research: Wrestling contrast: Yaroslav Amosov lands 11.1 takedowns/15 into Ian Machado Garry's 72% TDD.
- research: Form: Yaroslav Amosov holds the pre-fight-expectation-adjusted form edge (mixed vs hot over the last 5).
- research: Style record: Yaroslav Amosov is 100% against strikers in the UFC.
- research: Common opponents: 1 shared names on the record.
- recent fights, Ian Machado Garry: 2026-08-15 loss vs Islam Makhachev (U-DEC); 2025-11-22 win vs Belal Muhammad (U-DEC); 2025-04-26 win vs Carlos Prates (U-DEC)
- recent fights, Yaroslav Amosov: 2026-05-09 win vs Joel Alvarez (SUB); 2025-12-13 win vs Neil Magny (SUB); 2025-03-14 win vs Curtis Millender (SUB)
- independent model votes for Ian Machado Garry: logistic 49.4%, calibrated GBM 59.1%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Ian Machado Garry | Yaroslav Amosov |
|---|---:|---:|
| Age | 29.05 | 33.24 |
| Reach (cm) | 187.96 | unavailable |
| UFC fights | 12.00 | 2.00 |
| Days since UFC fight | 112.00 | 210.00 |
| Last 3: sig. strikes landed/min | 3.49 | 2.65 |
| Last 3: sig. strikes absorbed/min | 2.17 | 1.38 |
| Last 5: takedowns/15 min | 1.00 | 11.11 |
| Last 5: takedown defense (fraction) | 0.72 | unavailable |
| Last 5: control-time fraction | 0.14 | 0.61 |
| Last 5: opponent pre-fight Elo | 1793.05 | 1735.64 |

- skill-only research model P(Ian Machado Garry) = 0.567; vig-free market = 0.604 (gap -0.037). Market shown for comparison only.
- method: Ian Machado Garry by KO 18% / sub 6% / dec 33%; Yaroslav Amosov by KO 8% / sub 15% / dec 21%
- pick outcome: Ian Machado Garry by decision (33%)
- how it ends: finish 46% (R1 24% / R2 15% / R3 7%) vs. decision 54%
- likeliest endings: Ian Machado Garry by decision (33%), Yaroslav Amosov by decision (21%), Ian Machado Garry by KO/TKO, round 1 (10%)
- drivers (log-odds): diff_height_cm -0.31, diff_strike_elo +0.31, f1_reach_cm +0.25, f2_reach_cm +0.17, diff_opp_elo_l5 +0.16

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Ian Machado Garry by KO/TKO | 9.6% | 6.1% | 2.7% | **18.4%** |
| Ian Machado Garry by submission | 2.7% | 1.9% | 0.9% | **5.5%** |
| Yaroslav Amosov by KO/TKO | 4.2% | 2.3% | 1.0% | **7.6%** |
| Yaroslav Amosov by submission | 7.9% | 4.8% | 2.2% | **14.8%** |
| decision (either fighter) | — | — | — | **53.6%** |

## Luke Riley vs. Gabriel Santos — Featherweight
P(Luke Riley wins) = 0.649  ->  pick: Luke Riley (65%)
- research: Wrestling contrast: Gabriel Santos lands 3.8 takedowns/15 into Luke Riley's 38% TDD.
- research: Form: Luke Riley holds the pre-fight-expectation-adjusted form edge (hot vs mixed over the last 5).
- research: Style record: Gabriel Santos is 33% against strikers in the UFC.
- recent fights, Luke Riley: 2026-07-11 win vs Kai Kamaka III (KO/TKO); 2026-03-21 win vs Michael Aswell Jr. (U-DEC); 2025-11-22 win vs Bogdan Grad (KO/TKO)
- recent fights, Gabriel Santos: 2025-02-08 win vs Jack Jenkins (SUB); 2024-09-07 win vs Yizha (U-DEC); 2023-06-24 loss vs David Onama (KO/TKO)
- independent model votes for Luke Riley: logistic 66.3%, calibrated GBM 64.4%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Luke Riley | Gabriel Santos |
|---|---:|---:|
| Age | 27.43 | 30.02 |
| Reach (cm) | unavailable | 177.80 |
| UFC fights | 3.00 | 4.00 |
| Days since UFC fight | 147.00 | 665.00 |
| Last 3: sig. strikes landed/min | 6.67 | 4.24 |
| Last 3: sig. strikes absorbed/min | 3.86 | 3.52 |
| Last 5: takedowns/15 min | 0.00 | 3.80 |
| Last 5: takedown defense (fraction) | 0.38 | 0.88 |
| Last 5: control-time fraction | 0.01 | 0.36 |
| Last 5: opponent pre-fight Elo | 1514.74 | 1538.32 |

- skill-only research model P(Luke Riley) = 0.649; vig-free market = 0.537 (gap +0.112). Market shown for comparison only.
- method: Luke Riley by KO 40% / sub 6% / dec 19%; Gabriel Santos by KO 7% / sub 12% / dec 16%
- pick outcome: Luke Riley by KO/TKO, round 1 (method 40%; round given method 55%; exact outcome 22%)
- how it ends: finish 65% (R1 35% / R2 20% / R3 10%) vs. decision 35%
- likeliest endings: Luke Riley by KO/TKO, round 1 (22%), Luke Riley by decision (19%), Gabriel Santos by decision (16%)
- drivers (log-odds): f1_reach_cm -0.36, f2_reach_cm -0.31, diff_height_cm +0.30, diff_age +0.16, diff_strike_elo +0.13

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Luke Riley by KO/TKO | 22.2% | 11.8% | 6.1% | **40.1%** |
| Luke Riley by submission | 3.3% | 1.9% | 1.0% | **6.2%** |
| Gabriel Santos by KO/TKO | 3.7% | 2.3% | 1.2% | **7.1%** |
| Gabriel Santos by submission | 5.7% | 3.9% | 2.0% | **11.7%** |
| decision (either fighter) | — | — | — | **34.9%** |

## Levan Chokheli vs. Islam Dulatov — Welterweight
P(Levan Chokheli wins) = 0.420  ->  pick: Islam Dulatov (58%)
- research: Style: both profile as strikers — a same-look fight.
- research: Pace: Levan Chokheli is the volume striker (15.7 vs 5.1 SLpM).
- research: Last fights: Levan Chokheli won last time out; Islam Dulatov won last time out.
- recent fights, Levan Chokheli: 2026-06-20 win vs Leon Shahbazyan (KO/TKO); 2025-05-24 win vs Alexandre Goncalves (KO/TKO); 2024-09-07 loss vs Lorenz Larkin (KO/TKO)
- recent fights, Islam Dulatov: 2025-07-19 win vs Adam Fugitt (KO/TKO); 2024-10-08 win vs Vanilton Antunes (KO/TKO); 2024-02-10 win vs Ioannis Palaiologos (KO/TKO)
- independent model votes for Levan Chokheli: logistic 48.4%, calibrated GBM 39.9%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Levan Chokheli | Islam Dulatov |
|---|---:|---:|
| Age | 30.17 | 28.34 |
| Reach (cm) | 182.88 | 190.50 |
| UFC fights | 1.00 | 1.00 |
| Days since UFC fight | 168.00 | 504.00 |
| Last 3: sig. strikes landed/min | 15.65 | 5.12 |
| Last 3: sig. strikes absorbed/min | 0.00 | 3.41 |
| Last 5: takedowns/15 min | 0.00 | 0.00 |
| Last 5: takedown defense (fraction) | unavailable | 1.00 |
| Last 5: control-time fraction | 0.04 | 0.01 |
| Last 5: opponent pre-fight Elo | 1500.00 | 1514.69 |

- skill-only research model P(Levan Chokheli) = 0.420; vig-free market = 0.408 (gap +0.012). Market shown for comparison only.
- method: Levan Chokheli by KO 21% / sub 3% / dec 17%; Islam Dulatov by KO 37% / sub 7% / dec 15%
- pick outcome: Islam Dulatov by KO/TKO, round 1 (method 37%; round given method 61%; exact outcome 22%)
- how it ends: finish 68% (R1 40% / R2 19% / R3 8%) vs. decision 32%
- likeliest endings: Islam Dulatov by KO/TKO, round 1 (22%), Levan Chokheli by decision (17%), Islam Dulatov by decision (15%)
- drivers (log-odds): diff_age -0.12, diff_career_win_pct -0.07, f1_career_streak -0.06, diff_sapm_l5 +0.06, diff_style_grapple_strike -0.06

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Levan Chokheli by KO/TKO | 12.4% | 6.3% | 2.8% | **21.5%** |
| Levan Chokheli by submission | 1.7% | 0.9% | 0.4% | **3.0%** |
| Islam Dulatov by KO/TKO | 22.5% | 10.2% | 4.2% | **36.9%** |
| Islam Dulatov by submission | 3.8% | 1.9% | 0.8% | **6.6%** |
| decision (either fighter) | — | — | — | **32.0%** |

## Mairon Santos vs. Akbar Abdullaev — Lightweight
P(Mairon Santos wins) = 0.267  ->  pick: Akbar Abdullaev (73%)
- CAUTION: no UFC history for Akbar Abdullaev (debut or misspelled name?) — prediction is weak. Pro record outside the UFC: 13-0-0.
- context: debut: skill 64% and the market 27% pick different fighters — using the market
- research: Last fights: Mairon Santos won last time out.
- recent fights, Mairon Santos: 2025-12-06 win vs Muhammad Naimov (KO/TKO); 2025-05-17 win vs Sodiq Yusuff (U-DEC); 2025-03-08 win vs Francis Marshall (S-DEC)
- recent fights, Akbar Abdullaev: 2025-09-05 win vs Ibragim Dauev (KO/TKO); 2025-01-10 win vs Kai Tang (KO/TKO); 2024-05-03 win vs Halil Amir (KO/TKO)
- independent model votes for Mairon Santos: logistic 64.3%, calibrated GBM 64.4%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Mairon Santos | Akbar Abdullaev |
|---|---:|---:|
| Age | 26.49 | 29.21 |
| Reach (cm) | 182.88 | unavailable |
| UFC fights | 4.00 | 0.00 |
| Days since UFC fight | 364.00 | unavailable |
| Last 3: sig. strikes landed/min | 3.10 | unavailable |
| Last 3: sig. strikes absorbed/min | 2.30 | unavailable |
| Last 5: takedowns/15 min | 0.00 | unavailable |
| Last 5: takedown defense (fraction) | 0.69 | unavailable |
| Last 5: control-time fraction | 0.06 | unavailable |
| Last 5: opponent pre-fight Elo | 1557.67 | unavailable |

- skill-only research model P(Mairon Santos) = 0.644; vig-free market = 0.267 (gap +0.377). Market shown for comparison only.
- method: Mairon Santos by KO 10% / sub 2% / dec 15%; Akbar Abdullaev by KO 31% / sub 7% / dec 35%
- pick outcome: Akbar Abdullaev by decision (35%)
- how it ends: finish 51% (R1 28% / R2 16% / R3 8%) vs. decision 49%
- likeliest endings: Akbar Abdullaev by decision (35%), Akbar Abdullaev by KO/TKO, round 1 (17%), Mairon Santos by decision (15%)
- drivers (log-odds): diff_height_cm -0.33, f1_reach_cm +0.24, f2_reach_cm +0.18, diff_strike_elo +0.15, diff_age +0.13

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Mairon Santos by KO/TKO | 5.2% | 3.1% | 1.6% | **9.9%** |
| Mairon Santos by submission | 1.1% | 0.7% | 0.4% | **2.1%** |
| Akbar Abdullaev by KO/TKO | 17.5% | 9.4% | 4.5% | **31.4%** |
| Akbar Abdullaev by submission | 3.9% | 2.3% | 1.1% | **7.3%** |
| decision (either fighter) | — | — | — | **49.3%** |

## Magomed Tuchalov vs. Ion Cutelaba — Light Heavyweight
P(Magomed Tuchalov wins) = 0.680  ->  pick: Magomed Tuchalov (68%)
- research: Wrestling contrast: Magomed Tuchalov lands 8.0 takedowns/15 into Ion Cutelaba's 75% TDD.
- research: Form: Magomed Tuchalov holds the pre-fight-expectation-adjusted form edge (hot vs hot over the last 5).
- recent fights, Magomed Tuchalov: 2026-07-25 win vs Brendson Ribeiro (U-DEC); 2026-03-28 win vs Caio Machado (KO/TKO); 2026-01-31 win vs Siyaku Dumisa Nomvemve (KO/TKO)
- recent fights, Ion Cutelaba: 2026-06-20 loss vs Navajo Stirling (KO/TKO); 2026-03-14 win vs Oumar Sy (SUB); 2025-05-10 loss vs Modestas Bukauskas (S-DEC)
- independent model votes for Magomed Tuchalov: logistic 58.9%, calibrated GBM 71.0%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Magomed Tuchalov | Ion Cutelaba |
|---|---:|---:|
| Age | 26.93 | 32.97 |
| Reach (cm) | unavailable | 190.50 |
| UFC fights | 1.00 | 21.00 |
| Days since UFC fight | 133.00 | 168.00 |
| Last 3: sig. strikes landed/min | 2.33 | 3.28 |
| Last 3: sig. strikes absorbed/min | 2.60 | 3.64 |
| Last 5: takedowns/15 min | 8.00 | 3.62 |
| Last 5: takedown defense (fraction) | 1.00 | 0.75 |
| Last 5: control-time fraction | 0.29 | 0.24 |
| Last 5: opponent pre-fight Elo | 1422.33 | 1566.77 |

- skill-only research model P(Magomed Tuchalov) = 0.680; vig-free market = 0.616 (gap +0.064). Market shown for comparison only.
- method: Magomed Tuchalov by KO 29% / sub 15% / dec 24%; Ion Cutelaba by KO 13% / sub 6% / dec 13%
- pick outcome: Magomed Tuchalov by KO/TKO, round 1 (method 29%; round given method 57%; exact outcome 17%)
- how it ends: finish 63% (R1 34% / R2 20% / R3 9%) vs. decision 37%
- likeliest endings: Magomed Tuchalov by decision (24%), Magomed Tuchalov by KO/TKO, round 1 (17%), Ion Cutelaba by decision (13%)
- drivers (log-odds): diff_pre_ufc_major_org_share +0.42, diff_height_cm +0.40, f1_reach_cm -0.32, f2_reach_cm -0.32, diff_age +0.20

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Magomed Tuchalov by KO/TKO | 16.7% | 8.8% | 3.7% | **29.2%** |
| Magomed Tuchalov by submission | 8.0% | 4.6% | 2.0% | **14.6%** |
| Ion Cutelaba by KO/TKO | 6.8% | 4.2% | 2.0% | **13.0%** |
| Ion Cutelaba by submission | 3.0% | 2.0% | 1.0% | **5.9%** |
| decision (either fighter) | — | — | — | **37.3%** |

## Uran Satybaldiev vs. Ivan Gnizditskiy — Light Heavyweight
P(Uran Satybaldiev wins) = 0.579  ->  pick: Uran Satybaldiev (58%; close fight)
- CAUTION: no UFC history for Ivan Gnizditskiy (debut or misspelled name?) — prediction is weak. Pro record outside the UFC: 7-0-0.
- research: Last fights: Uran Satybaldiev won last time out.
- recent fights, Uran Satybaldiev: 2025-08-23 win vs Diyar Nurgozhay (SUB); 2025-04-05 loss vs Martin Buday (U-DEC); 2025-03-06 win vs Leon Soares (SUB)
- recent fights, Ivan Gnizditskiy: 2026-03-28 win vs Tursunbek Sodikov (KO/TKO); 2025-05-30 win vs Khurshidbek Bozarboev (KO/TKO); 2025-03-07 win vs Kevin Church (KO/TKO)
- independent model votes for Uran Satybaldiev: logistic 54.3%, calibrated GBM 59.1%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Uran Satybaldiev | Ivan Gnizditskiy |
|---|---:|---:|
| Age | 32.32 | 30.57 |
| Reach (cm) | 200.66 | unavailable |
| UFC fights | 2.00 | 0.00 |
| Days since UFC fight | 469.00 | unavailable |
| Last 3: sig. strikes landed/min | 2.14 | unavailable |
| Last 3: sig. strikes absorbed/min | 3.66 | unavailable |
| Last 5: takedowns/15 min | 0.00 | unavailable |
| Last 5: takedown defense (fraction) | 0.50 | unavailable |
| Last 5: control-time fraction | 0.08 | unavailable |
| Last 5: opponent pre-fight Elo | 1530.27 | unavailable |

- skill-only research model P(Uran Satybaldiev) = 0.579; vig-free market = 0.569 (gap +0.010). Market shown for comparison only.
- method: Uran Satybaldiev by KO 20% / sub 19% / dec 19%; Ivan Gnizditskiy by KO 23% / sub 5% / dec 14%
- pick outcome: Uran Satybaldiev by KO/TKO, round 1 (method 20%; round given method 58%; exact outcome 11%)
- how it ends: finish 67% (R1 39% / R2 20% / R3 9%) vs. decision 33%
- likeliest endings: Uran Satybaldiev by decision (19%), Ivan Gnizditskiy by decision (14%), Ivan Gnizditskiy by KO/TKO, round 1 (14%)
- drivers (log-odds): f1_reach_cm +0.39, diff_height_cm -0.34, f2_reach_cm +0.32, diff_style_grapple_strike +0.09, diff_strike_elo -0.09

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Uran Satybaldiev by KO/TKO | 11.4% | 5.8% | 2.5% | **19.7%** |
| Uran Satybaldiev by submission | 10.6% | 6.0% | 2.7% | **19.3%** |
| Ivan Gnizditskiy by KO/TKO | 13.8% | 6.5% | 2.8% | **23.1%** |
| Ivan Gnizditskiy by submission | 2.7% | 1.4% | 0.6% | **4.8%** |
| decision (either fighter) | — | — | — | **33.2%** |

## Abdul Hussein vs. Hecher Sosa — Bantamweight
P(Abdul Hussein wins) = 0.416  ->  pick: Hecher Sosa (58%)
- research: Pace: Hecher Sosa is the volume striker (6.9 vs 5.0 SLpM).
- research: Last fights: Abdul Hussein won last time out; Hecher Sosa won last time out.
- recent fights, Abdul Hussein: 2026-07-25 win vs Cody Gibson (SUB)
- recent fights, Hecher Sosa: 2026-03-14 win vs Luan Lacerda (U-DEC); 2025-09-16 win vs Macksom Lee (DEC); 2025-06-07 win vs Yaman Mjahed (KO/TKO)
- independent model votes for Abdul Hussein: logistic 59.6%, calibrated GBM 35.6%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Abdul Hussein | Hecher Sosa |
|---|---:|---:|
| Age | 29.34 | 31.28 |
| Reach (cm) | unavailable | 177.80 |
| UFC fights | 1.00 | 1.00 |
| Days since UFC fight | 133.00 | 266.00 |
| Last 3: sig. strikes landed/min | 4.96 | 6.93 |
| Last 3: sig. strikes absorbed/min | 3.35 | 4.13 |
| Last 5: takedowns/15 min | 1.14 | 0.00 |
| Last 5: takedown defense (fraction) | 0.67 | 0.64 |
| Last 5: control-time fraction | 0.59 | 0.04 |
| Last 5: opponent pre-fight Elo | 1402.19 | 1463.75 |

- skill-only research model P(Abdul Hussein) = 0.416; vig-free market = 0.617 (gap -0.201). Market shown for comparison only.
- method: Abdul Hussein by KO 8% / sub 12% / dec 22%; Hecher Sosa by KO 16% / sub 6% / dec 37%
- pick outcome: Hecher Sosa by decision (37%)
- how it ends: finish 42% (R1 22% / R2 13% / R3 7%) vs. decision 58%
- likeliest endings: Hecher Sosa by decision (37%), Abdul Hussein by decision (22%), Hecher Sosa by KO/TKO, round 1 (8%)
- drivers (log-odds): f1_reach_cm -0.44, diff_height_cm +0.39, f2_reach_cm -0.34, diff_opp_elo_l5 -0.11, diff_age +0.10

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Abdul Hussein by KO/TKO | 4.2% | 2.2% | 1.2% | **7.6%** |
| Abdul Hussein by submission | 6.5% | 3.9% | 2.1% | **12.4%** |
| Hecher Sosa by KO/TKO | 8.4% | 5.1% | 2.5% | **16.0%** |
| Hecher Sosa by submission | 2.8% | 1.9% | 1.0% | **5.6%** |
| decision (either fighter) | — | — | — | **58.4%** |

## Mateusz Rebecki vs. Elves Brener — Lightweight
P(Mateusz Rebecki wins) = 0.676  ->  pick: Mateusz Rebecki (68%)
- research: Wrestling contrast: Mateusz Rebecki lands 2.3 takedowns/15 into Elves Brener's 67% TDD.
- research: Last fights: Mateusz Rebecki won last time out; Elves Brener won last time out.
- research: Style record: Mateusz Rebecki is 50% against strikers in the UFC.
- research: Common opponents (1): Mateusz Rebecki's record against them is better.
- recent fights, Mateusz Rebecki: 2026-08-01 win vs Kyle Prepolec (KO/TKO); 2026-05-09 loss vs Grant Dawson (SUB); 2025-10-25 loss vs Ludovit Klein (M-DEC)
- recent fights, Elves Brener: 2026-09-26 win vs Josiah Harrell (KO/TKO); 2025-08-02 loss vs Esteban Ribovics (U-DEC); 2024-08-03 loss vs Joel Alvarez (KO/TKO)
- independent model votes for Mateusz Rebecki: logistic 77.1%, calibrated GBM 64.4%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Mateusz Rebecki | Elves Brener |
|---|---:|---:|
| Age | 34.09 | 29.19 |
| Reach (cm) | 167.64 | 182.88 |
| UFC fights | 9.00 | 7.00 |
| Days since UFC fight | 126.00 | 70.00 |
| Last 3: sig. strikes landed/min | 5.24 | 5.73 |
| Last 3: sig. strikes absorbed/min | 3.46 | 6.88 |
| Last 5: takedowns/15 min | 2.33 | 0.87 |
| Last 5: takedown defense (fraction) | 0.67 | 0.67 |
| Last 5: control-time fraction | 0.24 | 0.07 |
| Last 5: opponent pre-fight Elo | 1592.75 | 1540.62 |

- skill-only research model P(Mateusz Rebecki) = 0.676; vig-free market = 0.560 (gap +0.116). Market shown for comparison only.
- method: Mateusz Rebecki by KO 16% / sub 8% / dec 43%; Elves Brener by KO 12% / sub 6% / dec 14%
- pick outcome: Mateusz Rebecki by decision (43%)
- how it ends: finish 43% (R1 21% / R2 14% / R3 8%) vs. decision 57%
- likeliest endings: Mateusz Rebecki by decision (43%), Elves Brener by decision (14%), Mateusz Rebecki by KO/TKO, round 1 (8%)
- drivers (log-odds): diff_strike_elo +0.40, diff_style_reach_striker -0.22, diff_age -0.13, diff_age_past_prime -0.10, diff_pre_ufc_major_org_share +0.09

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Mateusz Rebecki by KO/TKO | 8.0% | 5.4% | 2.8% | **16.3%** |
| Mateusz Rebecki by submission | 3.9% | 2.9% | 1.5% | **8.3%** |
| Elves Brener by KO/TKO | 6.2% | 3.8% | 2.1% | **12.0%** |
| Elves Brener by submission | 3.0% | 2.0% | 1.2% | **6.2%** |
| decision (either fighter) | — | — | — | **57.2%** |

## Modestino Rodrigues vs. Matthieu Duclos — Middleweight
P(Modestino Rodrigues wins) = 0.393  ->  pick: Matthieu Duclos (61%)
- CAUTION: no UFC history for Modestino Rodrigues (debut or misspelled name?) — prediction is weak. Pro record outside the UFC: 7-1-0.
- research: Last fights: Matthieu Duclos won last time out.
- recent fights, Modestino Rodrigues: 2025-06-28 win vs Virgilio Ailton (KO/TKO); 2025-04-05 win vs Uilton Correa (KO/TKO); 2024-09-28 win vs Alvaro Luiz (KO/TKO)
- recent fights, Matthieu Duclos: 2026-09-05 win vs Luis Felipe Dias (KO/TKO); 2026-04-11 win vs Ilian Bouafia (KO/TKO); 2025-11-07 win vs Moacir Rocha (KO/TKO)
- independent model votes for Modestino Rodrigues: logistic 47.2%, calibrated GBM 36.7%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Modestino Rodrigues | Matthieu Duclos |
|---|---:|---:|
| Age | 23.16 | 31.67 |
| Reach (cm) | unavailable | 195.58 |
| UFC fights | 0.00 | 1.00 |
| Days since UFC fight | unavailable | 91.00 |
| Last 3: sig. strikes landed/min | unavailable | 3.93 |
| Last 3: sig. strikes absorbed/min | unavailable | 4.80 |
| Last 5: takedowns/15 min | unavailable | 0.00 |
| Last 5: takedown defense (fraction) | unavailable | unavailable |
| Last 5: control-time fraction | unavailable | 0.02 |
| Last 5: opponent pre-fight Elo | unavailable | 1540.00 |

- skill-only research model P(Modestino Rodrigues) = 0.393; vig-free market = 0.461 (gap -0.068). Market shown for comparison only.
- method: Modestino Rodrigues by KO 27% / sub 4% / dec 8%; Matthieu Duclos by KO 37% / sub 9% / dec 15%
- pick outcome: Matthieu Duclos by KO/TKO, round 1 (method 37%; round given method 55%; exact outcome 20%)
- how it ends: finish 76% (R1 43% / R2 23% / R3 11%) vs. decision 24%
- likeliest endings: Matthieu Duclos by KO/TKO, round 1 (20%), Modestino Rodrigues by KO/TKO, round 1 (16%), Matthieu Duclos by decision (15%)
- drivers (log-odds): f1_reach_cm -0.38, diff_height_cm +0.34, diff_age +0.33, f2_reach_cm -0.30, diff_elo -0.08

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Modestino Rodrigues by KO/TKO | 16.2% | 7.7% | 3.4% | **27.3%** |
| Modestino Rodrigues by submission | 2.1% | 1.1% | 0.5% | **3.8%** |
| Matthieu Duclos by KO/TKO | 19.9% | 11.0% | 5.6% | **36.5%** |
| Matthieu Duclos by submission | 4.6% | 2.8% | 1.5% | **8.9%** |
| decision (either fighter) | — | — | — | **23.5%** |

## Bruno Silva vs. Jafel Filho — Flyweight
P(Bruno Silva wins) = 0.355  ->  pick: Jafel Filho (65%)
- research: Wrestling contrast: Jafel Filho lands 3.2 takedowns/15 into Bruno Silva's 90% TDD.
- research: Form: Jafel Filho holds the pre-fight-expectation-adjusted form edge (cold vs mixed over the last 5).
- research: Style record: Jafel Filho is 50% against strikers in the UFC.
- research: Common opponents (1): Bruno Silva's record against them is better.
- recent fights, Bruno Silva: 2026-06-06 loss vs Edgar Chairez (SUB); 2026-03-14 loss vs Charles Johnson (S-DEC); 2025-10-18 win vs HyunSung Park (SUB)
- recent fights, Jafel Filho: 2026-04-25 loss vs Cody Durden (U-DEC); 2025-10-11 win vs Clayton Carpenter (SUB); 2025-05-31 loss vs Allan Nascimento (U-DEC)
- independent model votes for Bruno Silva: logistic 35.3%, calibrated GBM 35.6%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Bruno Silva | Jafel Filho |
|---|---:|---:|
| Age | unavailable | 33.59 |
| Reach (cm) | unavailable | 172.72 |
| UFC fights | 23.00 | 6.00 |
| Days since UFC fight | 182.00 | 224.00 |
| Last 3: sig. strikes landed/min | 4.32 | 1.21 |
| Last 3: sig. strikes absorbed/min | 4.45 | 1.53 |
| Last 5: takedowns/15 min | 1.92 | 3.17 |
| Last 5: takedown defense (fraction) | 0.90 | 0.45 |
| Last 5: control-time fraction | 0.19 | 0.38 |
| Last 5: opponent pre-fight Elo | 1550.01 | 1497.80 |

- skill-only research model P(Bruno Silva) = 0.355; vig-free market = 0.457 (gap -0.103). Market shown for comparison only.
- method: Bruno Silva by KO 13% / sub 9% / dec 14%; Jafel Filho by KO 9% / sub 33% / dec 23%
- pick outcome: Jafel Filho by submission, round 1 (method 33%; round given method 57%; exact outcome 19%)
- how it ends: finish 64% (R1 35% / R2 20% / R3 9%) vs. decision 36%
- likeliest endings: Jafel Filho by decision (23%), Jafel Filho by submission, round 1 (19%), Bruno Silva by decision (14%)
- drivers (log-odds): diff_height_cm +0.34, diff_strike_elo -0.31, f2_reach_cm -0.25, f1_reach_cm -0.24, diff_elo -0.09

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Bruno Silva by KO/TKO | 6.4% | 4.3% | 2.1% | **12.7%** |
| Bruno Silva by submission | 4.3% | 3.2% | 1.6% | **9.1%** |
| Jafel Filho by KO/TKO | 5.5% | 2.7% | 1.1% | **9.3%** |
| Jafel Filho by submission | 18.7% | 9.9% | 4.1% | **32.7%** |
| decision (either fighter) | — | — | — | **36.2%** |

## Pavel Andrusca vs. Mahammadali Osmanli — Bantamweight
P(Pavel Andrusca wins) = 0.815  ->  pick: Pavel Andrusca (81%)
- research: Wrestling contrast: Pavel Andrusca lands 4.0 takedowns/15 into Mahammadali Osmanli's 50% TDD.
- research: Form: Pavel Andrusca holds the pre-fight-expectation-adjusted form edge (hot vs cold over the last 5).
- recent fights, Pavel Andrusca: 2026-09-05 win vs Nathaniel Wood (U-DEC); 2026-07-23 win vs Pengchu Gexi (KO/TKO); 2025-11-15 win vs Zhawupasi Daermisi (KO/TKO)
- recent fights, Mahammadali Osmanli: 2026-09-26 loss vs Ilimbek Akylbek (DQ)
- independent model votes for Pavel Andrusca: logistic 83.9%, calibrated GBM 80.7%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Pavel Andrusca | Mahammadali Osmanli |
|---|---:|---:|
| Age | 24.58 | unavailable |
| Reach (cm) | unavailable | unavailable |
| UFC fights | 1.00 | 1.00 |
| Days since UFC fight | 91.00 | 70.00 |
| Last 3: sig. strikes landed/min | 3.33 | 2.59 |
| Last 3: sig. strikes absorbed/min | 1.87 | 2.59 |
| Last 5: takedowns/15 min | 4.00 | 0.00 |
| Last 5: takedown defense (fraction) | unavailable | 0.50 |
| Last 5: control-time fraction | 0.41 | 0.00 |
| Last 5: opponent pre-fight Elo | 1717.01 | 1500.00 |

- skill-only research model P(Pavel Andrusca) = 0.815; vig-free market = 0.522 (gap +0.293). Market shown for comparison only.
- method: Pavel Andrusca by KO 25% / sub 23% / dec 34%; Mahammadali Osmanli by KO 8% / sub 2% / dec 8%
- pick outcome: Pavel Andrusca by decision (34%)
- how it ends: finish 58% (R1 31% / R2 18% / R3 9%) vs. decision 42%
- likeliest endings: Pavel Andrusca by decision (34%), Pavel Andrusca by KO/TKO, round 1 (14%), Pavel Andrusca by submission, round 1 (12%)
- drivers (log-odds): diff_opp_elo_l5 +0.16, f1_age_past_prime +0.14, diff_strike_elo +0.14, f1_reach_cm +0.11, f2_reach_cm +0.09

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Pavel Andrusca by KO/TKO | 13.5% | 7.6% | 3.6% | **24.7%** |
| Pavel Andrusca by submission | 11.9% | 7.3% | 3.6% | **22.8%** |
| Mahammadali Osmanli by KO/TKO | 4.5% | 2.5% | 1.2% | **8.1%** |
| Mahammadali Osmanli by submission | 1.1% | 0.7% | 0.3% | **2.2%** |
| decision (either fighter) | — | — | — | **42.3%** |

## Marco Tulio vs. JunYong Park — Middleweight
P(Marco Tulio wins) = 0.608  ->  pick: Marco Tulio (61%)
- research: Style: both profile as strikers — a same-look fight.
- research: Pace: Marco Tulio is the volume striker (7.1 vs 4.3 SLpM).
- research: Last fights: Marco Tulio lost last time out; JunYong Park lost last time out.
- research: Style record: Marco Tulio is 50% against strikers in the UFC.
- recent fights, Marco Tulio: 2026-05-09 loss vs Roman Kopylov (U-DEC); 2025-11-08 loss vs Christian Leroy Duncan (KO/TKO); 2025-04-12 win vs Tresean Gore (KO/TKO)
- recent fights, JunYong Park: 2025-10-25 loss vs Ikram Aliskerov (U-DEC); 2025-06-21 win vs Ismail Naurdiev (U-DEC); 2024-10-12 win vs Brad Tavares (S-DEC)
- independent model votes for Marco Tulio: logistic 66.1%, calibrated GBM 59.1%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Marco Tulio | JunYong Park |
|---|---:|---:|
| Age | 32.48 | 35.77 |
| Reach (cm) | 187.96 | 185.42 |
| UFC fights | 4.00 | 13.00 |
| Days since UFC fight | 210.00 | 406.00 |
| Last 3: sig. strikes landed/min | 6.84 | 4.93 |
| Last 3: sig. strikes absorbed/min | 3.20 | 5.16 |
| Last 5: takedowns/15 min | 0.87 | 0.86 |
| Last 5: takedown defense (fraction) | 0.00 | 0.28 |
| Last 5: control-time fraction | 0.11 | 0.26 |
| Last 5: opponent pre-fight Elo | 1531.66 | 1589.94 |

- skill-only research model P(Marco Tulio) = 0.608; vig-free market = 0.616 (gap -0.007). Market shown for comparison only.
- method: Marco Tulio by KO 26% / sub 5% / dec 29%; JunYong Park by KO 7% / sub 14% / dec 18%
- pick outcome: Marco Tulio by decision (29%)
- how it ends: finish 52% (R1 28% / R2 16% / R3 8%) vs. decision 48%
- likeliest endings: Marco Tulio by decision (29%), JunYong Park by decision (18%), Marco Tulio by KO/TKO, round 1 (15%)
- drivers (log-odds): diff_opp_elo_l5 -0.18, diff_age +0.17, diff_elo -0.10, diff_age_past_prime +0.09, diff_career_win_pct +0.07

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Marco Tulio by KO/TKO | 14.5% | 7.9% | 3.8% | **26.2%** |
| Marco Tulio by submission | 2.8% | 1.7% | 0.8% | **5.3%** |
| JunYong Park by KO/TKO | 3.7% | 2.3% | 1.1% | **7.1%** |
| JunYong Park by submission | 6.7% | 4.6% | 2.3% | **13.6%** |
| decision (either fighter) | — | — | — | **47.8%** |

## Anvarbek Daniyalbekov vs. Robert Bryczek — Middleweight
P(Anvarbek Daniyalbekov wins) = 0.662  ->  pick: Anvarbek Daniyalbekov (66%)
- CAUTION: no UFC history for Anvarbek Daniyalbekov (debut or misspelled name?) — prediction is weak. Pro record outside the UFC: 14-1-0.
- research: Last fights: Robert Bryczek lost last time out.
- recent fights, Anvarbek Daniyalbekov: 2026-08-27 win vs Sergey Martynov (DEC); 2026-05-06 win vs Valmir da Silva (KO/TKO); 2026-01-30 win vs Marcus Atila (KO/TKO)
- recent fights, Robert Bryczek: 2026-09-26 loss vs Rodolfo Vieira (U-DEC); 2026-05-02 loss vs Cam Rowston (U-DEC); 2025-09-06 win vs Brad Tavares (KO/TKO)
- independent model votes for Anvarbek Daniyalbekov: logistic 72.0%, calibrated GBM 64.3%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Anvarbek Daniyalbekov | Robert Bryczek |
|---|---:|---:|
| Age | 31.53 | 36.42 |
| Reach (cm) | unavailable | 190.50 |
| UFC fights | 0.00 | 4.00 |
| Days since UFC fight | unavailable | 70.00 |
| Last 3: sig. strikes landed/min | unavailable | 2.92 |
| Last 3: sig. strikes absorbed/min | unavailable | 3.48 |
| Last 5: takedowns/15 min | unavailable | 0.26 |
| Last 5: takedown defense (fraction) | unavailable | 0.79 |
| Last 5: control-time fraction | unavailable | 0.03 |
| Last 5: opponent pre-fight Elo | unavailable | 1535.54 |

- skill-only research model P(Anvarbek Daniyalbekov) = 0.662; vig-free market = 0.674 (gap -0.012). Market shown for comparison only.
- method: Anvarbek Daniyalbekov by KO 35% / sub 7% / dec 24%; Robert Bryczek by KO 19% / sub 3% / dec 12%
- pick outcome: Anvarbek Daniyalbekov by KO/TKO, round 1 (method 35%; round given method 58%; exact outcome 20%)
- how it ends: finish 64% (R1 36% / R2 19% / R3 9%) vs. decision 36%
- likeliest endings: Anvarbek Daniyalbekov by decision (24%), Anvarbek Daniyalbekov by KO/TKO, round 1 (20%), Robert Bryczek by decision (12%)
- drivers (log-odds): f1_reach_cm -0.42, diff_height_cm +0.30, f2_reach_cm -0.28, diff_age +0.15, diff_strike_elo +0.11

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Anvarbek Daniyalbekov by KO/TKO | 20.2% | 10.2% | 4.7% | **35.2%** |
| Anvarbek Daniyalbekov by submission | 3.8% | 2.1% | 1.0% | **6.8%** |
| Robert Bryczek by KO/TKO | 9.9% | 5.8% | 2.9% | **18.5%** |
| Robert Bryczek by submission | 1.7% | 1.1% | 0.6% | **3.4%** |
| decision (either fighter) | — | — | — | **36.0%** |

---
*Simulation/educational project. No betting advice. The market knows more than this model.*