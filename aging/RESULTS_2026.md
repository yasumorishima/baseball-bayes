# Result: 2026 replication

Written by `aging/report_2026.py` from the run's files; rules in [PREREG_2026.md](PREREG_2026.md).

Run [51869943155](https://github.com/yasumorishima/baseball-bayes/actions/runs/51869943155), code `442f06d`, data `yasumorishima/mlb-stats@deaeb85`, files [`final2026-20261226T002616Z/`](runs/final2026-20261226T002616Z/).

Fits read: the first pair.

| fit | valid | divergences | tree-depth hits | max R-hat | min bulk ESS | NaN diagnostics |
|---|---|---|---|---|---|---|
| aging | yes | 0 | 0 | 1.0043 | 1,290 | 0 |
| no_aging | yes | 0 | 0 | 1.0043 | 1,636 | 0 |

## Readings (as pre-registered)

411 batters with PA >= 100 in 2026, 160,697 PA. Relative wOBA, PA-weighted MAE.

| comparison | season | MAE difference | 95% interval | reading |
|---|---|---|---|---|
| **H1** aging - marcel | **2026** | -0.00033 | [-0.00136, +0.00071] | indistinguishable |
| aging - marcel | 2025, already published | -0.00067 | [-0.00168, +0.00033] | indistinguishable |
| **H2** aging - no_aging | **2026** | -0.00126 | [-0.00201, -0.00054] | aging is better |
| aging - no_aging | 2025, already published | -0.00071 | [-0.00143, +0.00002] | indistinguishable |

The two seasons are shown side by side; their difference is not tested and they are not pooled.

Co-metric, RMSE (no decision):

| comparison | RMSE difference | 95% interval | interval against 0 |
|---|---|---|---|
| aging - marcel | -0.00042 | [-0.00153, +0.00068] | indistinguishable |
| aging - no_aging | -0.00130 | [-0.00202, -0.00057] | aging is better |

## Every model (descriptive)

Bias = PA-weighted mean of forecast minus actual. League average = every batter forecast at 0.

| model | MAE 2026 | RMSE 2026 | bias 2026 | MAE 2025 | bias 2025 |
|---|---|---|---|---|---|
| aging | 0.02587 | 0.03298 | -0.00192 | 0.02483 | -0.00260 |
| no_aging | 0.02713 | 0.03429 | -0.00004 | 0.02554 | -0.00063 |
| marcel | 0.02619 | 0.03341 | +0.00589 | 0.02550 | +0.00477 |
| league average | 0.02765 | 0.03522 | -0.00266 | 0.02963 | -0.00397 |

## Slices (descriptive, no reading)

MAE difference with a 95% interval, not corrected for looking at five slices twice.

| slice | batters 2026 | aging - marcel 2026 | aging - no_aging 2026 | aging - marcel 2025 | aging - no_aging 2025 |
|---|---|---|---|---|---|
| PA 100-299 | 161 | -0.00263 [-0.00467, -0.00053] | -0.00063 [-0.00182, +0.00056] | -0.00467 [-0.00648, -0.00285] | -0.00100 [-0.00231, +0.00030] |
| PA 300+ | 250 | +0.00025 [-0.00091, +0.00143] | -0.00142 [-0.00226, -0.00057] | +0.00012 [-0.00099, +0.00125] | -0.00066 [-0.00148, +0.00017] |
| age 26 or younger | 136 | -0.00092 [-0.00308, +0.00125] | -0.00089 [-0.00182, +0.00006] | -0.00082 [-0.00283, +0.00115] | -0.00040 [-0.00129, +0.00054] |
| age 27-30 | 162 | +0.00048 [-0.00090, +0.00183] | +0.00002 [-0.00034, +0.00038] | -0.00093 [-0.00215, +0.00030] | +0.00009 [-0.00032, +0.00050] |
| age 31 or older | 113 | -0.00073 [-0.00244, +0.00103] | -0.00355 [-0.00583, -0.00127] | -0.00009 [-0.00219, +0.00196] | -0.00234 [-0.00472, +0.00005] |

## Aging curve (descriptive)

Relative wOBA against the peak, posterior median [90% band]. The training seasons overlap: 2026 adds one season to the ten of the 2025 test.

| age | trained to 2025 | trained to 2024 |
|---|---|---|
| 21 | -0.017 [-0.022, -0.011] | -0.017 [-0.023, -0.012] |
| 24 | -0.003 [-0.005, -0.001] | -0.003 [-0.005, -0.001] |
| 27 | -0.000 [-0.001, +0.000] | -0.000 [-0.001, +0.000] |
| 30 | -0.006 [-0.008, -0.004] | -0.006 [-0.008, -0.004] |
| 33 | -0.019 [-0.023, -0.016] | -0.019 [-0.023, -0.016] |
| 36 | -0.040 [-0.046, -0.034] | -0.040 [-0.046, -0.034] |
| 40 | -0.075 [-0.088, -0.061] | -0.073 [-0.088, -0.058] |

Peak age, trained to 2025: 26 (0.56), 27 (0.34), 25 (0.07); maximum outside 21-40 in 0.7% of draws.

Peak age, trained to 2024: 26 (0.52), 27 (0.42), 25 (0.04); maximum outside 21-40 in 0.9% of draws.
