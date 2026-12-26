# Development tracker, 2026

Written by `development/report_2026.py` from `out/calibration_2026.json` and `out/tracker_2026.csv`; rule in [RULE_2026.md](RULE_2026.md), merged before the run.

![The ten batters furthest above and below their expected line in 2026](out/tracker_2026.gif)

## Checks

| check | result | reading |
|---|---|---|
| **C1** spread, 411 batters | 9.7% outside the 90% interval, sd of z 0.996 | **pass** |
| C2 tails | 21 above, 19 below, p = 0.44 | not shown |
| C3 mean z, 30-99 PA minus 100+ PA (76 against 411) | -0.538 [-0.796, -0.287] | lower with little playing time |
| C4 correlation of the 2025 z with the 2026 z, 315 batters | +0.004 [-0.128, +0.136] | indistinguishable |

C3 and C4: 98.3% intervals. A pass of C1 is weak evidence, because the overall error was known before the rule. C2 on 2025 was 28 above and 14 below; that lean is not shown on 2026. Both playing-time groups together: 22 above, 24 below (no reading). C3 does not tell a slump that cost playing time from a decline before the season.

The 25 batters above their line in 2025 had a mean z of +0.00 in 2026, the 8 below it +0.35 (no reading): their new line already contained 2025.

## By group (no reading)

| group | n | outside 90% | above | below | sd of z | mean z |
|---|---|---|---|---|---|---|
| all | 411 | 9.7% | 21 | 19 | 0.996 | -0.02 |
| age 25 or younger | 97 | 5.2% | 3 | 2 | 0.973 | +0.06 |
| age 26-30 | 201 | 10.4% | 11 | 10 | 1.016 | +0.02 |
| age 31 or older | 113 | 12.4% | 7 | 7 | 0.975 | -0.16 |
| PA 100-299 | 161 | 12.4% | 8 | 12 | 1.019 | -0.27 |
| PA 300+ | 250 | 8.0% | 13 | 7 | 0.949 | +0.14 |
| all, 2025 | 410 | 10.2% | 28 | 14 | 0.975 | -0.02 |

## Outside the 90% forecast

wOBA against the league, in points (1 pt = .001). If the model were exactly right about 41 batters would be here, so a name is a season outside the forecast, **not proof that the batter became better or worse**. The last column is how far the season moves the model's own estimate of his talent; the rest it takes as luck or a one-season matter. Batters without an MLB season before 2026 are not in the table.

### Above (21)

| batter | age | PA | expected | actual | z | estimate of talent moves by |
|---|---|---|---|---|---|---|
| Pete Crow-Armstrong | 24 | 726 | -1 | +83 | +3.09 | +32 |
| Jake Bauers | 30 | 578 | -19 | +64 | +2.86 | +29 |
| Miguel Vargas | 26 | 704 | -19 | +47 | +2.39 | +24 |
| Jac Caglianone | 23 | 553 | -33 | +44 | +2.35 | +35 |
| Austin Hedges | 33 | 247 | -94 | -4 | +2.35 | +19 |
| Donovan Walton | 32 | 268 | -58 | +40 | +2.29 | +39 |
| Ty France | 31 | 500 | -7 | +56 | +2.18 | +16 |
| Andrés Chaparro | 27 | 228 | -23 | +66 | +2.11 | +27 |
| Curtis Mead | 25 | 329 | -23 | +54 | +2.10 | +24 |
| Ben Rice | 27 | 667 | +9 | +68 | +2.04 | +24 |
| Mickey Gasper | 30 | 225 | -40 | +45 | +1.94 | +27 |
| Willson Contreras | 34 | 535 | +20 | +75 | +1.92 | +15 |
| Randy Arozarena | 31 | 670 | +13 | +62 | +1.87 | +14 |
| Randal Grichuk | 34 | 280 | -11 | +53 | +1.79 | +12 |
| Justin Foscue | 27 | 247 | -40 | +37 | +1.78 | +29 |
| Gabriel Moreno | 26 | 549 | +13 | +64 | +1.70 | +17 |
| Endy Rodríguez | 26 | 159 | -28 | +54 | +1.70 | +20 |
| Josh Jung | 28 | 444 | -7 | +46 | +1.69 | +15 |
| Oneil Cruz | 27 | 419 | +2 | +55 | +1.68 | +14 |
| Tyrone Taylor | 32 | 241 | -25 | +39 | +1.65 | +12 |
| Brice Turang | 26 | 680 | -3 | +42 | +1.65 | +14 |

### Below (19)

| batter | age | PA | expected | actual | z | estimate of talent moves by |
|---|---|---|---|---|---|---|
| Jorge Polanco | 32 | 145 | +5 | -120 | -2.70 | -13 |
| Ha-Seong Kim | 30 | 147 | -12 | -136 | -2.67 | -15 |
| Ke'Bryan Hayes | 29 | 242 | -27 | -125 | -2.62 | -16 |
| Vladimir Guerrero Jr. | 27 | 609 | +56 | -11 | -2.50 | -18 |
| TJ Friedl | 30 | 272 | +8 | -80 | -2.45 | -16 |
| Carlos Narváez | 27 | 285 | -7 | -98 | -2.39 | -26 |
| Jarren Duran | 29 | 608 | +17 | -43 | -2.17 | -17 |
| Rob Refsnyder | 35 | 129 | -5 | -109 | -2.09 | -13 |
| Austin Riley | 29 | 630 | +28 | -26 | -1.99 | -16 |
| Matt Wallner | 28 | 135 | +27 | -63 | -1.85 | -12 |
| Lourdes Gurriel Jr. | 32 | 201 | +0 | -74 | -1.81 | -10 |
| Kyle Tucker | 29 | 627 | +50 | +2 | -1.79 | -14 |
| Christopher Morel | 27 | 105 | -5 | -100 | -1.77 | -8 |
| José Ramírez | 33 | 544 | +34 | -15 | -1.76 | -12 |
| Marcell Ozuna | 35 | 280 | +21 | -41 | -1.75 | -10 |
| Tyler Heineman | 35 | 200 | -36 | -112 | -1.72 | -19 |
| Ezequiel Tovar | 24 | 506 | +3 | -46 | -1.68 | -14 |
| Noelvi Marte | 24 | 201 | -5 | -75 | -1.66 | -14 |
| Trea Turner | 33 | 700 | +24 | -19 | -1.65 | -13 |
