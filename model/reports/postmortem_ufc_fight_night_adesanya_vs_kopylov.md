# December 5, 2026 · Adesanya vs. Kopylov

The frozen card picked **7 of 13 recorded winners**, **4 of 13 methods** and **1 of 8 predicted finish rounds**. Two picks matched the winner, method and round (or decision). All 14 announced bouts were mapped. The last local feed packet for Israel Adesanya vs. Roman Kopylov had no winner. The feed log records an orderly shutdown.

## Pre-fight picks

| First fighter | Opponent | Published chance for first fighter | Rebuilt chance | Published pick | Published method | Logged result |
|---|---|---:|---:|---|---|---|
| Ian Machado Garry | Yaroslav Amosov | 56.7% | 52.8% | Ian Machado Garry | DEC | Ian Machado Garry, SUB R4 |
| Luke Riley | Gabriel Santos | 64.9% | 62.7% | Luke Riley | KO/TKO R1 | Luke Riley, DEC |
| Levan Chokheli | Islam Dulatov | 42.0% | 44.6% | Islam Dulatov | KO/TKO R1 | Levan Chokheli, DEC |
| Mairon Santos | Akbar Abdullaev | 27.4% | 27.4% | Akbar Abdullaev | DEC | Mairon Santos, KO/TKO R2 |
| Magomed Tuchalov | Ion Cutelaba | 68.0% | 65.6% | Magomed Tuchalov | KO/TKO R1 | Magomed Tuchalov, DEC |
| Uran Satybaldiev | Ivan Gnizditskiy | 57.9% | 53.7% | Uran Satybaldiev | KO/TKO R1 | Uran Satybaldiev, KO/TKO R2 |
| Abdul Hussein | Hecher Sosa | 41.6% | 43.3% | Hecher Sosa | DEC | Abdul Hussein, DEC |
| Mateusz Rebecki | Elves Brener | 67.6% | 69.3% | Mateusz Rebecki | DEC | Elves Brener, KO/TKO R2 |
| Modestino Rodrigues | Matthieu Letho Duclos | 59.6% | 57.0% | Modestino Rodrigues | KO/TKO R1 | Matthieu Letho Duclos, DEC |
| Bruno Gustavo da Silva | Jafel Filho | 29.8% | 29.1% | Jafel Filho | SUB R1 | Jafel Filho, SUB R1 |
| Pavel Andrusca | Mehemmedeli Osmanli | 77.1% | 71.8% | Pavel Andrusca | DEC | Pavel Andrusca, DEC |
| Marco Tulio | Park Jun-yong | 71.3% | 72.0% | Marco Tulio | KO/TKO R1 | Park Jun-yong, DEC |
| Anvarbek Daniyalbekov | Robert Bryczek | 66.2% | 66.8% | Anvarbek Daniyalbekov | KO/TKO R1 | Anvarbek Daniyalbekov, DEC |

The debut market override changed one winner. The skill blend gave Mairon Santos 64.4%, the published market-based pick gave him 27.4%, and he won. Two further costly probability errors were Marco Tulio at 71.3% and Mateusz Rebecki at 67.6%. Both lost. The December 5 data alone are too small to select a different blend or remove the override.

The frozen card scheduled Ian Machado Garry vs. Yaroslav Amosov for three rounds. The final ESPN packet reports a fourth-round submission. A three-round forecast assigns zero probability to that timing. The local sources establish the disagreement. They leave open when the fight length became known.

| Frozen forecast | Picks correct | Log loss | Brier score |
|---|---:|---:|---:|
| Published card | 7/13 | 0.7142 | 0.2595 |
| Skill blend | 8/13 | 0.6484 | 0.2287 |
| Logistic regression | 9/13 | 0.6353 | 0.2195 |
| Calibrated GBM | 8/13 | 0.6608 | 0.2349 |
| Market, priced bouts only | 8/11 | 0.6730 | 0.2388 |

## Trading journal

The session recorded 18 orders and 17 fills for 282 contracts across five matchups. The journal implies **$87.18 spent, $13.00 returned and a $74.18 net loss**, using the recorded fills, fees and ESPN results. Phase totals are independently rounded to cents.

| Order phase | Fills | Cost | Returned | Net |
|---|---:|---:|---:|---:|
| Pre-fight | 6 | $23.23 | $12.00 | −$11.23 |
| Mid-round | 11 | $63.94 | $1.00 | −$62.94 |
| Between rounds | 0 | $0.00 | $0.00 | $0.00 |

Positions on Amosov and Gabriel Santos lost $30.31 and $23.09 respectively, all mid-round. The pre-fight card picked both opponents. Hecher Sosa and Rebecki accounted for the other losing positions. Only Magomed Tuchalov returned money. The new execution rule would exclude those 11 mid-round fills. Available budget and subsequent orders could have changed, so an alternate session's P&L remains unknown.

## In-play replay

Each row uses the first usable journal packet for each bout in that phase and round. The comparison uses the same bouts and their frozen or last observed pre-fight probabilities. The in-play artifact records training data through September 16, 2023. The retrospective model scores at these timestamps can differ from the probabilities at the actual order times.

| Observation | Bouts | Model correct | Prior correct | Model log loss | Prior log loss |
|---|---:|---:|---:|---:|---:|
| During round 1 | 12 | 7 | 7 | 0.6812 | 0.6882 |
| After round 1 | 13 | 7 | 8 | 0.7101 | 0.6572 |
| During round 2 | 12 | 7 | 7 | 0.7305 | 0.6825 |
| After round 2 | 11 | 8 | 6 | 0.6424 | 0.6989 |
| During round 3 | 9 | 6 | 6 | 0.5028 | 0.6153 |

The update worsened log loss after round one and improved it after round two. Bouts recur across rows, and the later rounds cover fewer fights. The mid-round model was trained only on fights that continued beyond a completed round. Mid-round execution is now restricted to paper sessions.

## Verification after the fixes

The rebuilt default card policy again picked 7/13 with log loss 0.7282, versus 0.7142 when published. For the longer comparison, both artifacts use pre-2022 tuning and the same semiannual walk-forward splits. The table scores the actual card policy including its debut override. The previous artifact and features were preserved before retraining.

| Period | Bouts | Prior accuracy | Rebuilt accuracy | Prior log loss | Rebuilt log loss |
|---|---:|---:|---:|---:|---:|
| 2022–2023 | 1,010 | 61.58% | 62.08% | 0.6427 | 0.6436 |
| 2024–Nov 21, 2026 | 1,540 | 65.13% | 65.00% | 0.6314 | 0.6304 |

The historical data have no priced rows in the later period, so that period measures the skill forecast alone. Both periods have previously informed research. The accuracy and log-loss differences are small and mixed.

A local 14-fight replay took 25.2 seconds cold and 1.9 seconds warm, with identical output. Changing only the card odds took 1.8 seconds and preserved every skill probability. Replaying the UFC 334 cutoff recovered the same three prior UFC fights, five regional records and 59.2% skill estimate for both spellings of Bia Mesquita.

### Local evidence

- [Frozen December 5 forecasts](card_predictions_ufc_fight_night_adesanya_vs_kopylov.parquet) and [announced fight lengths and prices](../cards/ufc_fight_night_adesanya_vs_kopylov.yaml)
- [Recorded trading journal](../trading-state/ledger.sqlite3), [ESPN observations and rotated files](../trading-state/) and [gateway log](../trading-state/logs/feed.log)
- [Validation evaluation](evaluation_valid.md) and [2024 onward evaluation](evaluation_test.md)
- Replay from the model directory with `python -m octagon.inplay.replay --event-id 600062700`.
