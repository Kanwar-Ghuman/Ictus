# UFC Fight Night: Procházka vs. Stirling — 2026-11-21

Point-in-time predictions from 8845 historical fights. Educational output — NOT betting advice; the backtest shows this model does not beat the market.

Name spellings resolved against ufcstats: Jiří Procházka -> Jiri Prochazka

Prediction mode: **skill_only**. Odds, ranking nudges and social sentiment do not change these probabilities.
Historical results available through 2026-11-14.

## Jiri Prochazka vs. Navajo Stirling — Light Heavyweight
P(Jiri Prochazka wins) = 0.279  ->  pick: Navajo Stirling (72%)
- research: Style: both profile as strikers — a same-look fight.
- research: Form: Navajo Stirling holds the pre-fight-expectation-adjusted form edge (hot vs hot over the last 5).
- research: Style record: Jiri Prochazka is 67% against strikers in the UFC.
- recent fights, Jiri Prochazka: 2026-04-11 loss vs Carlos Ulberg (KO/TKO); 2025-10-04 win vs Khalil Rountree Jr. (KO/TKO); 2025-01-18 win vs Jamahal Hill (KO/TKO)
- recent fights, Navajo Stirling: 2026-08-01 win vs Jan Blachowicz (KO/TKO); 2026-06-20 win vs Ion Cutelaba (KO/TKO); 2026-03-28 win vs Bruno Lopes (KO/TKO)
- independent model votes for Jiri Prochazka: logistic 27.9%, calibrated GBM 27.8%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Jiri Prochazka | Navajo Stirling |
|---|---:|---:|
| Age | 34.10 | 29.04 |
| Reach (cm) | 203.20 | 200.66 |
| UFC fights | 9.00 | 6.00 |
| Days since UFC fight | 224.00 | 112.00 |
| Last 3: sig. strikes landed/min | 6.10 | 7.35 |
| Last 3: sig. strikes absorbed/min | 5.83 | 2.45 |
| Last 5: takedowns/15 min | 0.35 | 1.19 |
| Last 5: takedown defense (fraction) | unavailable | 0.71 |
| Last 5: control-time fraction | 0.06 | 0.23 |
| Last 5: opponent pre-fight Elo | 1735.42 | 1554.27 |

- skill-only research model P(Jiri Prochazka) = 0.279; vig-free market = 0.384 (gap -0.106). Market shown for comparison only.
- method: Jiri Prochazka by KO 18% / sub 3% / dec 7%; Navajo Stirling by KO 43% / sub 6% / dec 24%
- pick outcome: Navajo Stirling by KO/TKO, round 1 (method 43%; round given method 40%; exact outcome 17%)
- how it ends: finish 69% (R1 28% / R2 19% / R3 12% / R4 6% / R5 5%) vs. decision 31%
- likeliest endings: Navajo Stirling by decision (24%), Navajo Stirling by KO/TKO, round 1 (17%), Navajo Stirling by KO/TKO, round 2 (12%)
- drivers (log-odds): diff_strike_elo -0.34, diff_age -0.17, diff_opp_elo_l5 +0.14, diff_sapm_l5 -0.09, diff_career_win_pct -0.06

| ending | R1 | R2 | R3 | R4 | R5 | any round |
|---|---|---|---|---|---|---|
| Jiri Prochazka by KO/TKO | 7.5% | 5.1% | 2.9% | 1.5% | 1.1% | **18.1%** |
| Jiri Prochazka by submission | 1.0% | 0.8% | 0.5% | 0.3% | 0.2% | **2.8%** |
| Navajo Stirling by KO/TKO | 17.2% | 12.1% | 7.0% | 3.6% | 3.0% | **42.8%** |
| Navajo Stirling by submission | 1.9% | 1.5% | 1.1% | 0.6% | 0.4% | **5.5%** |
| decision (either fighter) | — | — | — | — | — | **30.7%** |

## Aljamain Sterling vs. Kevin Vallejos — Featherweight
P(Aljamain Sterling wins) = 0.576  ->  pick: Aljamain Sterling (58%; close fight)
- research: Wrestling contrast: Aljamain Sterling lands 4.0 takedowns/15 into Kevin Vallejos's 90% TDD.
- research: Form: Kevin Vallejos holds the pre-fight-expectation-adjusted form edge (mixed vs hot over the last 5).
- research: Style record: Aljamain Sterling is 77% against strikers in the UFC.
- recent fights, Aljamain Sterling: 2026-04-25 win vs Youssef Zalal (U-DEC); 2025-08-23 win vs Brian Ortega (U-DEC); 2024-12-07 loss vs Movsar Evloev (U-DEC)
- recent fights, Kevin Vallejos: 2026-03-14 win vs Josh Emmett (KO/TKO); 2025-12-13 win vs Giga Chikadze (KO/TKO); 2025-08-02 win vs Danny Silva (U-DEC)
- independent model votes for Aljamain Sterling: logistic 70.3%, calibrated GBM 53.3%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Aljamain Sterling | Kevin Vallejos |
|---|---:|---:|
| Age | 37.31 | 24.95 |
| Reach (cm) | 180.34 | 172.72 |
| UFC fights | 23.00 | 4.00 |
| Days since UFC fight | 210.00 | 252.00 |
| Last 3: sig. strikes landed/min | 2.80 | 5.83 |
| Last 3: sig. strikes absorbed/min | 1.51 | 3.36 |
| Last 5: takedowns/15 min | 4.02 | 1.06 |
| Last 5: takedown defense (fraction) | 0.43 | 0.90 |
| Last 5: control-time fraction | 0.41 | 0.12 |
| Last 5: opponent pre-fight Elo | 1714.10 | 1583.93 |

- skill-only research model P(Aljamain Sterling) = 0.576; vig-free market = 0.461 (gap +0.115). Market shown for comparison only.
- method: Aljamain Sterling by KO 13% / sub 12% / dec 33%; Kevin Vallejos by KO 18% / sub 3% / dec 21%
- pick outcome: Aljamain Sterling by decision (33%)
- how it ends: finish 46% (R1 23% / R2 15% / R3 8%) vs. decision 54%
- likeliest endings: Aljamain Sterling by decision (33%), Kevin Vallejos by decision (21%), Kevin Vallejos by KO/TKO, round 1 (9%)
- drivers (log-odds): diff_strike_elo +0.38, diff_age -0.38, diff_elo +0.12, diff_opp_elo_l5 +0.10, diff_age_past_prime -0.10

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Aljamain Sterling by KO/TKO | 6.2% | 4.4% | 2.4% | **13.0%** |
| Aljamain Sterling by submission | 5.3% | 4.1% | 2.3% | **11.7%** |
| Kevin Vallejos by KO/TKO | 9.5% | 5.4% | 3.2% | **18.1%** |
| Kevin Vallejos by submission | 1.6% | 1.0% | 0.6% | **3.3%** |
| decision (either fighter) | — | — | — | **54.0%** |

## Dan Hooker vs. Brian Ortega — Lightweight
P(Dan Hooker wins) = 0.493  ->  pick: Brian Ortega (51%; close fight)
- research: Pace: Dan Hooker is the volume striker (4.8 vs 3.2 SLpM).
- research: Form: Dan Hooker holds the pre-fight-expectation-adjusted form edge (cold vs cold over the last 5).
- research: Style record: Dan Hooker is 55% against strikers in the UFC.
- research: Common opponents (1): Brian Ortega's record against them is better.
- recent fights, Dan Hooker: 2026-09-05 loss vs Salahdine Parnasse (KO/TKO); 2026-01-31 loss vs Benoit Saint Denis (KO/TKO); 2025-11-22 loss vs Arman Tsarukyan (SUB)
- recent fights, Brian Ortega: 2025-08-23 loss vs Aljamain Sterling (U-DEC); 2024-09-14 loss vs Diego Lopes (U-DEC); 2024-02-24 win vs Yair Rodriguez (SUB)
- independent model votes for Dan Hooker: logistic 47.4%, calibrated GBM 50.0%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Dan Hooker | Brian Ortega |
|---|---:|---:|
| Age | 36.77 | 35.75 |
| Reach (cm) | 190.50 | 175.26 |
| UFC fights | 25.00 | 14.00 |
| Days since UFC fight | 77.00 | 455.00 |
| Last 3: sig. strikes landed/min | 2.58 | 2.86 |
| Last 3: sig. strikes absorbed/min | 7.22 | 5.59 |
| Last 5: takedowns/15 min | 0.00 | 1.12 |
| Last 5: takedown defense (fraction) | 0.68 | 0.50 |
| Last 5: control-time fraction | 0.10 | 0.11 |
| Last 5: opponent pre-fight Elo | 1686.84 | 1776.45 |

- skill-only research model P(Dan Hooker) = 0.493; vig-free market = 0.628 (gap -0.134). Market shown for comparison only.
- method: Dan Hooker by KO 24% / sub 5% / dec 20%; Brian Ortega by KO 15% / sub 14% / dec 22%
- pick outcome: Brian Ortega by decision (22%)
- how it ends: finish 58% (R1 30% / R2 18% / R3 10%) vs. decision 42%
- likeliest endings: Brian Ortega by decision (22%), Dan Hooker by decision (20%), Dan Hooker by KO/TKO, round 1 (12%)
- drivers (log-odds): diff_strike_elo +0.33, diff_style_reach_striker +0.18, diff_opp_elo_l5 -0.13, diff_elo -0.12, diff_age -0.10

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Dan Hooker by KO/TKO | 12.5% | 7.6% | 4.1% | **24.1%** |
| Dan Hooker by submission | 2.5% | 1.7% | 0.9% | **5.1%** |
| Brian Ortega by KO/TKO | 8.0% | 4.6% | 2.3% | **14.9%** |
| Brian Ortega by submission | 7.1% | 4.5% | 2.3% | **13.9%** |
| decision (either fighter) | — | — | — | **41.9%** |

## Kyoji Horiguchi vs. Asu Almabayev — Flyweight
P(Kyoji Horiguchi wins) = 0.634  ->  pick: Kyoji Horiguchi (63%)
- research: Wrestling contrast: Kyoji Horiguchi lands 2.6 takedowns/15 into Asu Almabayev's 50% TDD.
- research: Last fights: Kyoji Horiguchi lost last time out; Asu Almabayev won last time out.
- research: Common opponents: 1 shared names on the record.
- recent fights, Kyoji Horiguchi: 2026-06-20 loss vs Manel Kape (KO/TKO); 2026-02-07 win vs Amir Albazi (U-DEC); 2025-11-22 win vs Tagir Ulanbekov (SUB)
- recent fights, Asu Almabayev: 2026-06-27 win vs Charles Johnson (SUB); 2025-11-22 win vs Alex Perez (SUB); 2025-07-26 win vs Jose Ochoa (U-DEC)
- independent model votes for Kyoji Horiguchi: logistic 68.1%, calibrated GBM 61.8%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Kyoji Horiguchi | Asu Almabayev |
|---|---:|---:|
| Age | 36.11 | 32.82 |
| Reach (cm) | 167.64 | 165.10 |
| UFC fights | 11.00 | 8.00 |
| Days since UFC fight | 154.00 | 147.00 |
| Last 3: sig. strikes landed/min | 3.73 | 2.21 |
| Last 3: sig. strikes absorbed/min | 1.02 | 2.24 |
| Last 5: takedowns/15 min | 2.57 | 3.63 |
| Last 5: takedown defense (fraction) | 0.85 | 0.50 |
| Last 5: control-time fraction | 0.30 | 0.37 |
| Last 5: opponent pre-fight Elo | 1628.91 | 1577.52 |

- method: Kyoji Horiguchi by KO 15% / sub 6% / dec 42%; Asu Almabayev by KO 4% / sub 9% / dec 23%
- pick outcome: Kyoji Horiguchi by decision (42%)
- how it ends: finish 34% (R1 17% / R2 11% / R3 6%) vs. decision 66%
- likeliest endings: Kyoji Horiguchi by decision (42%), Asu Almabayev by decision (23%), Kyoji Horiguchi by KO/TKO, round 1 (7%)
- drivers (log-odds): diff_strike_elo +0.48, diff_age -0.15, diff_age_past_prime -0.11, diff_opp_elo_l5 +0.10, diff_style_grapple_strike -0.08

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Kyoji Horiguchi by KO/TKO | 7.3% | 5.0% | 2.9% | **15.2%** |
| Kyoji Horiguchi by submission | 2.6% | 2.0% | 1.2% | **5.8%** |
| Asu Almabayev by KO/TKO | 2.3% | 1.4% | 0.8% | **4.5%** |
| Asu Almabayev by submission | 4.2% | 2.9% | 1.6% | **8.7%** |
| decision (either fighter) | — | — | — | **65.9%** |

## Jared Cannonier vs. Ikram Aliskerov — Middleweight
P(Jared Cannonier wins) = 0.198  ->  pick: Ikram Aliskerov (80%)
- research: Wrestling contrast: Ikram Aliskerov lands 3.9 takedowns/15 into Jared Cannonier's 73% TDD.
- research: Form: Ikram Aliskerov holds the pre-fight-expectation-adjusted form edge (cold vs hot over the last 5).
- research: Style record: Ikram Aliskerov is 80% against strikers in the UFC.
- research: Common opponents: 1 shared names on the record.
- recent fights, Jared Cannonier: 2026-07-18 loss vs Christian Leroy Duncan (U-DEC); 2025-08-16 loss vs Michael Page (U-DEC); 2025-02-15 win vs Gregory Rodrigues (KO/TKO)
- recent fights, Ikram Aliskerov: 2026-06-27 win vs Brunno Ferreira (U-DEC); 2025-10-25 win vs JunYong Park (U-DEC); 2025-04-26 win vs Andre Muniz (KO/TKO)
- independent model votes for Jared Cannonier: logistic 20.9%, calibrated GBM 19.5%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Jared Cannonier | Ikram Aliskerov |
|---|---:|---:|
| Age | 42.68 | 33.95 |
| Reach (cm) | 195.58 | 193.04 |
| UFC fights | 21.00 | 6.00 |
| Days since UFC fight | 126.00 | 147.00 |
| Last 3: sig. strikes landed/min | 2.93 | 5.21 |
| Last 3: sig. strikes absorbed/min | 4.19 | 3.24 |
| Last 5: takedowns/15 min | 1.55 | 3.86 |
| Last 5: takedown defense (fraction) | 0.73 | 1.00 |
| Last 5: control-time fraction | 0.26 | 0.40 |
| Last 5: opponent pre-fight Elo | 1662.66 | 1665.79 |

- skill-only research model P(Jared Cannonier) = 0.198; vig-free market = 0.275 (gap -0.077). Market shown for comparison only.
- method: Jared Cannonier by KO 10% / sub 2% / dec 8%; Ikram Aliskerov by KO 34% / sub 18% / dec 28%
- pick outcome: Ikram Aliskerov by KO/TKO, round 1 (method 34%; round given method 54%; exact outcome 18%)
- how it ends: finish 64% (R1 33% / R2 20% / R3 10%) vs. decision 36%
- likeliest endings: Ikram Aliskerov by decision (28%), Ikram Aliskerov by KO/TKO, round 1 (18%), Ikram Aliskerov by KO/TKO, round 2 (11%)
- drivers (log-odds): diff_pre_ufc_major_org_share -0.40, diff_age -0.30, diff_strike_elo -0.17, diff_age_past_prime -0.08, diff_elo -0.08

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Jared Cannonier by KO/TKO | 4.6% | 3.2% | 2.0% | **9.8%** |
| Jared Cannonier by submission | 0.7% | 0.5% | 0.3% | **1.5%** |
| Ikram Aliskerov by KO/TKO | 18.4% | 10.7% | 5.0% | **34.1%** |
| Ikram Aliskerov by submission | 9.2% | 5.9% | 2.9% | **18.0%** |
| decision (either fighter) | — | — | — | **36.5%** |

## Aleksandre Topuria vs. Santiago Luna — Bantamweight
P(Aleksandre Topuria wins) = 0.259  ->  pick: Santiago Luna (74%)
- research: Wrestling contrast: Santiago Luna lands 2.3 takedowns/15 into Aleksandre Topuria's 100% TDD.
- research: Form: Aleksandre Topuria holds the pre-fight-expectation-adjusted form edge (hot vs hot over the last 5).
- research: Style record: Santiago Luna is 100% against strikers in the UFC.
- recent fights, Aleksandre Topuria: 2025-11-22 win vs Bekzat Almakhan (U-DEC); 2025-02-08 win vs Colby Thicknesse (U-DEC); 2023-05-20 win vs Johan Segas (KO/TKO)
- recent fights, Santiago Luna: 2026-06-06 loss vs Bryce Mitchell (SUB); 2026-02-28 win vs Angel Pacheco (U-DEC); 2025-09-13 win vs Quang Le (KO/TKO)
- independent model votes for Aleksandre Topuria: logistic 25.1%, calibrated GBM 26.1%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Aleksandre Topuria | Santiago Luna |
|---|---:|---:|
| Age | 30.81 | 22.29 |
| Reach (cm) | 172.72 | 187.96 |
| UFC fights | 2.00 | 3.00 |
| Days since UFC fight | 364.00 | 168.00 |
| Last 3: sig. strikes landed/min | 2.93 | 4.74 |
| Last 3: sig. strikes absorbed/min | 2.57 | 2.76 |
| Last 5: takedowns/15 min | 1.50 | 2.30 |
| Last 5: takedown defense (fraction) | 1.00 | 0.57 |
| Last 5: control-time fraction | 0.25 | 0.17 |
| Last 5: opponent pre-fight Elo | 1508.80 | 1540.52 |

- skill-only research model P(Aleksandre Topuria) = 0.259; vig-free market = 0.705 (gap -0.446). Market shown for comparison only.
- method: Aleksandre Topuria by KO 5% / sub 3% / dec 17%; Santiago Luna by KO 26% / sub 14% / dec 34%
- pick outcome: Santiago Luna by decision (34%)
- how it ends: finish 49% (R1 24% / R2 16% / R3 8%) vs. decision 51%
- likeliest endings: Santiago Luna by decision (34%), Aleksandre Topuria by decision (17%), Santiago Luna by KO/TKO, round 1 (14%)
- drivers (log-odds): diff_age -0.34, diff_style_reach_striker -0.17, diff_strike_elo -0.17, diff_opp_elo_l5 -0.07, diff_elo +0.05

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Aleksandre Topuria by KO/TKO | 2.6% | 1.8% | 1.0% | **5.4%** |
| Aleksandre Topuria by submission | 1.5% | 1.1% | 0.7% | **3.3%** |
| Santiago Luna by KO/TKO | 13.5% | 8.2% | 4.3% | **26.0%** |
| Santiago Luna by submission | 6.8% | 4.6% | 2.5% | **13.9%** |
| decision (either fighter) | — | — | — | **51.3%** |

## Shamil Gaziev vs. Tallison Teixeira — Heavyweight
P(Shamil Gaziev wins) = 0.303  ->  pick: Tallison Teixeira (70%)
- research: Wrestling contrast: Tallison Teixeira lands 2.7 takedowns/15 into Shamil Gaziev's 67% TDD.
- research: Last fights: Shamil Gaziev won last time out; Tallison Teixeira lost last time out.
- research: Style record: Tallison Teixeira is 50% against strikers in the UFC.
- recent fights, Shamil Gaziev: 2026-08-22 win vs Kennedy Nzechukwu (KO/TKO); 2026-05-02 loss vs Brando Pericic (KO/TKO); 2025-11-22 loss vs Waldo Cortes Acosta (KO/TKO)
- recent fights, Tallison Teixeira: 2026-05-30 loss vs Sergei Pavlovich (KO/TKO); 2026-01-31 win vs Tai Tuivasa (U-DEC); 2025-07-12 loss vs Derrick Lewis (KO/TKO)
- independent model votes for Shamil Gaziev: logistic 31.1%, calibrated GBM 30.0%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Shamil Gaziev | Tallison Teixeira |
|---|---:|---:|
| Age | 36.78 | 26.96 |
| Reach (cm) | 198.12 | 210.82 |
| UFC fights | 7.00 | 4.00 |
| Days since UFC fight | 91.00 | 175.00 |
| Last 3: sig. strikes landed/min | 4.29 | 3.33 |
| Last 3: sig. strikes absorbed/min | 8.92 | 3.57 |
| Last 5: takedowns/15 min | 1.52 | 2.68 |
| Last 5: takedown defense (fraction) | 0.67 | unavailable |
| Last 5: control-time fraction | 0.53 | 0.43 |
| Last 5: opponent pre-fight Elo | 1567.06 | 1622.30 |

- skill-only research model P(Shamil Gaziev) = 0.303; vig-free market = 0.635 (gap -0.332). Market shown for comparison only.
- method: Shamil Gaziev by KO 17% / sub 2% / dec 11%; Tallison Teixeira by KO 43% / sub 8% / dec 19%
- pick outcome: Tallison Teixeira by KO/TKO, round 1 (method 43%; round given method 61%; exact outcome 26%)
- how it ends: finish 70% (R1 42% / R2 20% / R3 8%) vs. decision 30%
- likeliest endings: Tallison Teixeira by KO/TKO, round 1 (26%), Tallison Teixeira by decision (19%), Tallison Teixeira by KO/TKO, round 2 (12%)
- drivers (log-odds): diff_age -0.39, diff_strike_elo -0.19, diff_opp_elo_l5 -0.11, diff_r1_loss_rate +0.08, diff_age_past_prime -0.07

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Shamil Gaziev by KO/TKO | 9.7% | 5.3% | 2.4% | **17.3%** |
| Shamil Gaziev by submission | 0.9% | 0.6% | 0.3% | **1.8%** |
| Tallison Teixeira by KO/TKO | 26.4% | 11.8% | 4.7% | **43.0%** |
| Tallison Teixeira by submission | 4.7% | 2.3% | 0.9% | **7.9%** |
| decision (either fighter) | — | — | — | **30.0%** |

## Amir Albazi vs. Alessandro Costa — Flyweight
P(Amir Albazi wins) = 0.613  ->  pick: Amir Albazi (61%)
- research: Pace: Alessandro Costa is the volume striker (3.8 vs 2.1 SLpM).
- research: Form: Alessandro Costa holds the pre-fight-expectation-adjusted form edge (mixed vs hot over the last 5).
- research: Style record: Alessandro Costa is 67% against strikers in the UFC.
- research: Rematch: they have met 1 time previously; Amir Albazi won the last one 1435 days ago.
- recent fights, Amir Albazi: 2026-02-07 loss vs Kyoji Horiguchi (U-DEC); 2024-11-02 loss vs Brandon Moreno (U-DEC); 2023-06-03 win vs Kai Kara-France (S-DEC)
- recent fights, Alessandro Costa: 2026-07-11 win vs Cody Durden (SUB); 2026-06-06 win vs Matt Schnell (KO/TKO); 2026-04-04 win vs Stewart Nicoll (KO/TKO)
- independent model votes for Amir Albazi: logistic 69.2%, calibrated GBM 58.7%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Amir Albazi | Alessandro Costa |
|---|---:|---:|
| Age | 33.07 | 30.81 |
| Reach (cm) | 172.72 | 170.18 |
| UFC fights | 7.00 | 8.00 |
| Days since UFC fight | 287.00 | 133.00 |
| Last 3: sig. strikes landed/min | 1.88 | 4.21 |
| Last 3: sig. strikes absorbed/min | 4.68 | 4.21 |
| Last 5: takedowns/15 min | 0.92 | 1.21 |
| Last 5: takedown defense (fraction) | 0.60 | 0.82 |
| Last 5: control-time fraction | 0.23 | 0.12 |
| Last 5: opponent pre-fight Elo | 1611.54 | 1466.48 |

- skill-only research model P(Amir Albazi) = 0.613; vig-free market = 0.499 (gap +0.115). Market shown for comparison only.
- method: Amir Albazi by KO 13% / sub 15% / dec 34%; Alessandro Costa by KO 11% / sub 4% / dec 23%
- pick outcome: Amir Albazi by decision (34%)
- how it ends: finish 43% (R1 21% / R2 14% / R3 8%) vs. decision 57%
- likeliest endings: Amir Albazi by decision (34%), Alessandro Costa by decision (23%), Amir Albazi by submission, round 1 (7%)
- drivers (log-odds): diff_strike_elo -0.14, diff_opp_elo_l5 +0.13, diff_age -0.13, diff_career_win_pct +0.09, diff_grapple_elo +0.08

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Amir Albazi by KO/TKO | 6.6% | 4.1% | 1.9% | **12.7%** |
| Amir Albazi by submission | 7.1% | 5.0% | 2.4% | **14.6%** |
| Alessandro Costa by KO/TKO | 5.4% | 3.5% | 2.2% | **11.0%** |
| Alessandro Costa by submission | 2.0% | 1.4% | 0.9% | **4.4%** |
| decision (either fighter) | — | — | — | **57.3%** |

## Jake Matthews vs. Tahir Abdullayev — Catchweight (172 lb)
P(Jake Matthews wins) = 0.577  ->  pick: Jake Matthews (58%; close fight)
- research: Wrestling contrast: Tahir Abdullayev lands 2.1 takedowns/15 into Jake Matthews's 73% TDD.
- research: Form: Tahir Abdullayev holds the pre-fight-expectation-adjusted form edge (hot vs hot over the last 5).
- recent fights, Jake Matthews: 2026-05-30 win vs Carlston Harris (U-DEC); 2025-09-27 loss vs Neil Magny (SUB); 2025-07-12 win vs Chidi Njokuani (SUB)
- recent fights, Tahir Abdullayev: 2026-06-27 win vs Jefferson Nascimento (KO/TKO); 2025-10-25 win vs Siavash Dadras (SUB); 2025-09-13 win vs Alimjon Shadmanov (SUB)
- independent model votes for Jake Matthews: logistic 47.7%, calibrated GBM 61.0%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Jake Matthews | Tahir Abdullayev |
|---|---:|---:|
| Age | 32.26 | 29.80 |
| Reach (cm) | 185.42 | 185.42 |
| UFC fights | 24.00 | 1.00 |
| Days since UFC fight | 175.00 | 147.00 |
| Last 3: sig. strikes landed/min | 2.60 | 2.56 |
| Last 3: sig. strikes absorbed/min | 2.15 | 2.42 |
| Last 5: takedowns/15 min | 0.51 | 2.07 |
| Last 5: takedown defense (fraction) | 0.73 | 1.00 |
| Last 5: control-time fraction | 0.31 | 0.22 |
| Last 5: opponent pre-fight Elo | 1572.11 | 1500.00 |

- skill-only research model P(Jake Matthews) = 0.577; vig-free market = 0.683 (gap -0.106). Market shown for comparison only.
- method: Jake Matthews by KO 17% / sub 14% / dec 27%; Tahir Abdullayev by KO 13% / sub 5% / dec 24%
- pick outcome: Jake Matthews by decision (27%)
- how it ends: finish 50% (R1 24% / R2 16% / R3 9%) vs. decision 50%
- likeliest endings: Jake Matthews by decision (27%), Tahir Abdullayev by decision (24%), Jake Matthews by KO/TKO, round 1 (8%)
- drivers (log-odds): diff_strike_elo +0.43, diff_elo +0.15, diff_age -0.13, diff_opp_elo_l5 +0.13, diff_career_win_pct -0.09

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Jake Matthews by KO/TKO | 8.4% | 5.8% | 2.9% | **17.1%** |
| Jake Matthews by submission | 6.5% | 4.9% | 2.6% | **14.0%** |
| Tahir Abdullayev by KO/TKO | 6.9% | 4.0% | 2.4% | **13.3%** |
| Tahir Abdullayev by submission | 2.5% | 1.6% | 1.0% | **5.2%** |
| decision (either fighter) | — | — | — | **50.4%** |

## Nikolas Motta vs. Dom Mar Fan — Lightweight
P(Nikolas Motta wins) = 0.394  ->  pick: Dom Mar Fan (61%)
- research: Style: both profile as strikers — a same-look fight.
- research: Form: Nikolas Motta holds the pre-fight-expectation-adjusted form edge (mixed vs mixed over the last 5).
- research: Style record: Nikolas Motta is 40% against strikers in the UFC.
- recent fights, Nikolas Motta: 2025-06-21 loss vs Nazim Sadykhov (KO/TKO); 2024-11-23 win vs Maheshate (U-DEC); 2024-01-13 win vs Tom Nolan (KO/TKO)
- recent fights, Dom Mar Fan: 2026-05-02 loss vs Kody Steele (SUB); 2026-01-31 win vs Sangwook Kim (U-DEC); 2024-11-30 win vs Tom Pratt (SUB)
- independent model votes for Nikolas Motta: logistic 44.5%, calibrated GBM 37.6%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Nikolas Motta | Dom Mar Fan |
|---|---:|---:|
| Age | 33.78 | 26.67 |
| Reach (cm) | 177.80 | 190.50 |
| UFC fights | 7.00 | 2.00 |
| Days since UFC fight | 518.00 | 203.00 |
| Last 3: sig. strikes landed/min | 6.51 | 5.28 |
| Last 3: sig. strikes absorbed/min | 6.36 | 3.64 |
| Last 5: takedowns/15 min | 0.00 | 0.79 |
| Last 5: takedown defense (fraction) | 0.82 | 0.82 |
| Last 5: control-time fraction | 0.05 | 0.19 |
| Last 5: opponent pre-fight Elo | 1521.03 | 1475.95 |

- skill-only research model P(Nikolas Motta) = 0.394; vig-free market = 0.387 (gap +0.006). Market shown for comparison only.
- method: Nikolas Motta by KO 23% / sub 4% / dec 12%; Dom Mar Fan by KO 32% / sub 9% / dec 19%
- pick outcome: Dom Mar Fan by KO/TKO, round 1 (method 32%; round given method 58%; exact outcome 19%)
- how it ends: finish 68% (R1 39% / R2 20% / R3 9%) vs. decision 32%
- likeliest endings: Dom Mar Fan by decision (19%), Dom Mar Fan by KO/TKO, round 1 (19%), Nikolas Motta by KO/TKO, round 1 (13%)
- drivers (log-odds): diff_age -0.26, diff_strike_elo -0.18, diff_pre_ufc_major_org_share +0.10, diff_r1_loss_rate +0.09, diff_career_win_pct +0.08

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Nikolas Motta by KO/TKO | 12.9% | 6.7% | 3.0% | **22.6%** |
| Nikolas Motta by submission | 2.4% | 1.4% | 0.6% | **4.4%** |
| Dom Mar Fan by KO/TKO | 18.7% | 9.5% | 4.1% | **32.3%** |
| Dom Mar Fan by submission | 4.9% | 2.8% | 1.2% | **8.9%** |
| decision (either fighter) | — | — | — | **31.7%** |

## Diyar Nurgozhay vs. Alik Lorenz — Light Heavyweight
P(Diyar Nurgozhay wins) = 0.729  ->  pick: Diyar Nurgozhay (73%)
- CAUTION: no UFC history for Alik Lorenz (debut or misspelled name?) — prediction is weak. Pro record outside the UFC: 8-2-0.
- research: Last fights: Diyar Nurgozhay won last time out.
- recent fights, Diyar Nurgozhay: 2026-08-08 win vs Bruno Lopes (KO/TKO); 2026-03-07 win vs Rafael Tobias (U-DEC); 2025-08-23 loss vs Uran Satybaldiev (SUB)
- recent fights, Alik Lorenz: 2026-08-18 win vs Mahamed Aly (KO/TKO); 2026-03-13 win vs Gabriel Thimoteo (KO/TKO); 2025-08-26 loss vs Abdul-Rakhman Yakhyaev (KO/TKO)
- independent model votes for Diyar Nurgozhay: logistic 69.8%, calibrated GBM 73.9%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Diyar Nurgozhay | Alik Lorenz |
|---|---:|---:|
| Age | 29.58 | 29.82 |
| Reach (cm) | 187.96 | 195.58 |
| UFC fights | 4.00 | 0.00 |
| Days since UFC fight | 105.00 | unavailable |
| Last 3: sig. strikes landed/min | 6.55 | unavailable |
| Last 3: sig. strikes absorbed/min | 2.42 | unavailable |
| Last 5: takedowns/15 min | 1.54 | unavailable |
| Last 5: takedown defense (fraction) | 0.70 | unavailable |
| Last 5: control-time fraction | 0.09 | unavailable |
| Last 5: opponent pre-fight Elo | 1478.97 | unavailable |

- skill-only research model P(Diyar Nurgozhay) = 0.729; vig-free market = 0.689 (gap +0.039). Market shown for comparison only.
- method: Diyar Nurgozhay by KO 40% / sub 9% / dec 24%; Alik Lorenz by KO 15% / sub 4% / dec 8%
- pick outcome: Diyar Nurgozhay by KO/TKO, round 1 (method 40%; round given method 57%; exact outcome 23%)
- how it ends: finish 68% (R1 39% / R2 20% / R3 9%) vs. decision 32%
- likeliest endings: Diyar Nurgozhay by decision (24%), Diyar Nurgozhay by KO/TKO, round 1 (23%), Diyar Nurgozhay by KO/TKO, round 2 (12%)
- drivers (log-odds): diff_pre_ufc_finish_loss_rate +0.29, diff_strike_elo +0.22, diff_career_win_pct +0.06, diff_age +0.05, diff_style_grapple_strike +0.05

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Diyar Nurgozhay by KO/TKO | 22.9% | 11.9% | 5.4% | **40.1%** |
| Diyar Nurgozhay by submission | 4.7% | 2.7% | 1.2% | **8.6%** |
| Alik Lorenz by KO/TKO | 8.8% | 4.3% | 1.9% | **15.0%** |
| Alik Lorenz by submission | 2.1% | 1.2% | 0.5% | **3.8%** |
| decision (either fighter) | — | — | — | **32.4%** |

## Shoaib Yousaf vs. John Mitchell — Lightweight
P(Shoaib Yousaf wins) = 0.440  ->  pick: John Mitchell (56%; close fight)
- CAUTION: no UFC history for Shoaib Yousaf (debut or misspelled name?) — prediction is weak. Pro record outside the UFC: 14-3-0.
- CAUTION: no UFC history for John Mitchell (debut or misspelled name?) — prediction is weak. Pro record outside the UFC: 3-2-0.
- context: debut: skill 67% and the market 44% pick different fighters — using the market
- recent fights, Shoaib Yousaf: 2026-09-26 win vs Tariel Abbasov (KO/TKO); 2026-02-14 win vs Arley Figueiredo Vaz (KO/TKO); 2025-10-18 win vs Cristiano Cruz (KO/TKO)
- recent fights, John Mitchell: 2017-04-15 win vs Chenglin Wu (KO/TKO); 2016-10-15 win vs Kevin Bentley (KO/TKO); 2014-11-15 win vs Billy McAlees (KO/TKO)
- independent model votes for Shoaib Yousaf: logistic 80.5%, calibrated GBM 62.7%. Their spread is a sensitivity check, not a confidence interval.

| Pre-fight evidence | Shoaib Yousaf | John Mitchell |
|---|---:|---:|
| Age | 31.29 | unavailable |
| Reach (cm) | unavailable | unavailable |
| UFC fights | 0.00 | 0.00 |
| Days since UFC fight | unavailable | unavailable |
| Last 3: sig. strikes landed/min | unavailable | unavailable |
| Last 3: sig. strikes absorbed/min | unavailable | unavailable |
| Last 5: takedowns/15 min | unavailable | unavailable |
| Last 5: takedown defense (fraction) | unavailable | unavailable |
| Last 5: control-time fraction | unavailable | unavailable |
| Last 5: opponent pre-fight Elo | unavailable | unavailable |

- skill-only research model P(Shoaib Yousaf) = 0.672; vig-free market = 0.440 (gap +0.232). Market shown for comparison only.
- method: Shoaib Yousaf by KO 27% / sub 8% / dec 9%; John Mitchell by KO 32% / sub 5% / dec 19%
- pick outcome: John Mitchell by KO/TKO, round 1 (method 32%; round given method 61%; exact outcome 19%)
- how it ends: finish 71% (R1 44% / R2 19% / R3 9%) vs. decision 29%
- likeliest endings: John Mitchell by KO/TKO, round 1 (19%), John Mitchell by decision (19%), Shoaib Yousaf by KO/TKO, round 1 (17%)
- drivers (log-odds): diff_pre_ufc_finish_loss_rate +0.24, f2_pre_ufc_layoff_days -0.12, f1_age_past_prime +0.10, f1_pre_ufc_layoff_days -0.09, f2_age_past_prime +0.09

| ending | R1 | R2 | R3 | any round |
|---|---|---|---|---|
| Shoaib Yousaf by KO/TKO | 16.8% | 7.0% | 3.1% | **26.9%** |
| Shoaib Yousaf by submission | 4.7% | 2.2% | 1.0% | **7.8%** |
| John Mitchell by KO/TKO | 19.3% | 8.5% | 3.9% | **31.6%** |
| John Mitchell by submission | 3.0% | 1.5% | 0.7% | **5.2%** |
| decision (either fighter) | — | — | — | **28.5%** |

---
*Simulation/educational project. No betting advice. The market knows more than this model.*