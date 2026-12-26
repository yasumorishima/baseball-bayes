# Pre-registration: replication of the aging test on 2026

Committed **before** any 2026 projection was fitted or scored. The question,
models, priors, sampler, validity rule, fallback, metric, bootstrap and
readings are those of [PREREG.md](PREREG.md), run by the same frozen files.
Only the seasons and the data revision change: train on 2015-2025, project
2026. A change after this commit goes in "Amendments" with its date and
reason; the first run is reported whatever it shows, and there is one run.

## Question

Does the Bayesian aging model project next-season batter wOBA better than
Marcel, and does the aging drift itself help? The 2025 test read
"indistinguishable" twice (H1 -0.00067 [-0.00168, +0.00033], H2 -0.00071
[-0.00143, +0.00002]). This asks the same of a second season.

What "better" means here: a smaller PA-weighted absolute error of the next
season's wOBA relative to the league, for batters who then had 100 PA or more.
A do-nothing forecast (every batter = league average) is reported next to the
three models; on 2025 it was clearly behind (MAE 0.0296 against 0.0248-0.0255).

## Data

DATASET_REVISION: deaeb85b8601c64981cd2082d06941f2d20f5f3f

- `marts/mart_batter_season.parquet` of `yasumorishima/mlb-stats` at that
  commit (2026-10-19). 2026 is complete there: `is_partial` false on all 662
  rows, 183,849 PA.
- `prepare.py` at that commit: training 7,049 player-seasons, 1,748 players,
  ages 19-45; evaluation 411 batters (PA >= 100 in 2026, at least one training
  season). Slice sizes: 161 with 100-299 PA, 250 with
  300 or more; 136 aged 26 or younger, 162 aged 27-30, 113 aged 31 or older.
- Against the input of the 2025 test (`7746d62`), PA, wOBA and age of the
  seasons up to 2025 are identical; `primary_position` differs in 1 row (2016).
- The newest marts commit on 2026-12-26 (`0ecc1868`) gives the same model input
  (`stan_data.json` identical) and the same evaluation players, PA and ages. Of
  the targets only the largest difference between the two was computed: 6e-17.

## What was already known about 2026

2026 is not an unseen season for the people and tools of this project. None of
the following fitted or scored this model or the Marcel of this test, but it is
not nothing:

- `mlb-data-pipeline`: the 2025 -> 2026 decision-pair rules for batters
  (data revision `e006cbe`) and the process-reliability test read 2026 wOBA in
  aggregate; the team-wins forecast read 2026 team results.
- `baseball-mlops` (2026-12-22): 2026 wOBA of 377 batters was scored against
  another Marcel, on absolute wOBA, and each batter's 2026 value is in its
  `evaluation/results/scored_batter.csv`. That Marcel forecast too high (mean
  +0.0087) and lost to a machine-learning ensemble (MAE 0.0285 against 0.0270).
  By PA band the ensemble was ahead among batters with 100-299 PA (-0.0043
  [-0.0065, -0.0020]) and level with it from 300 PA (0.0000).
- The league wOBA of 2026 up to the 2025 test's revision (0.3166, season not
  complete) is printed in that test's `meta.json`.

So a 2026 loss of Marcel would not be a surprise. How far that carries over is
open: the other Marcel regresses to a fixed .320 with 1,000 PA, this one to the
mean league wOBA of 2023-2025 (about .314) with 1,200 PA. Nothing in the frozen
code was changed in response, and every setting is copied from 2026-09-26. For
this file only counts, PA and ages were read, no 2026 batter's wOBA and no error.

## Readings

- **H1 (primary): aging - marcel. H2: aging - no_aging.** PA-weighted MAE,
  paired bootstrap over players (10,000, seed 20260926), 95% interval. Entirely
  below 0 = "aging is better", entirely above 0 = "aging is worse", otherwise
  "indistinguishable". H1 is the one primary comparison; H2 is secondary and its
  interval is not widened for being the second.
- Expected resolution, from the 2025 run: half-widths about 0.0010 (H1) and
  0.0007 (H2). If the true differences were exactly the 2025 estimates, this
  test would read "better" with a chance of about 25% for H1 and about 50% for
  H2. "Indistinguishable" again is therefore a likely outcome even if the model
  is truly better by that much, and will not be written as "no difference".
- 2025 and 2026 are shown side by side. They are **not pooled**, the difference
  between them is not tested, and no pooled number is added later.
- If H1 or H2 reads differently in the two seasons, both readings stand as they
  are; neither replaces the other.

## Report

`aging/report_2026.py` (frozen below) writes `aging/RESULTS_2026.md` from the
run's files, all of it, whatever moved. Beyond the readings, descriptive and
without any reading: RMSE, bias, the league-average forecast, the slices PA
100-299 / 300+ and age 26 or younger / 27-30 / 31 or older, the curve and the
peak age. The slices and the script were written with the 2025 run at hand. There,
aging was ahead of Marcel among batters with 100-299 PA (-0.0047 [-0.0065,
-0.0029]) and level with it from 300 PA (+0.0001), the same pattern as against the other
Marcel in 2026 (above); it is shown here, not tested. PA is the target season's own, so these slices are not something a
forecaster could select on.

The md5 list is checked again with `md5sum -c` before the report is written.

## If the run fails

- It stops before the Evaluate step has printed anything (download, install,
  compile or push refused earlier): nothing was read. It may be started again
  unchanged, and every attempt is listed in the report's pull request.
- It stops at or after Evaluate (the log is public, so the result has been
  seen): that attempt is the run. Its printed result is reported, it is not
  repeated.
- It hits the 300-minute limit: invalid, reported as such, not repeated.

The runner's system image is not pinned and may differ from September's.

## What this does not claim

As in PREREG.md: one season, one league, one statistic; players who stop
playing because they got worse bias every aging curve, this one included. The
2025 and 2026 tests share ten training seasons and many players, so they are not
two independent confirmations.

## Frozen files (md5)

```
e8d138e86fd83e10ebca981162c79f3a  aging/prepare.py
0ec115a2a04a624db4edf1f828c4f397  aging/aging.stan
85b89c4d5ce50266518b23cffb1176e7  aging/fit.py
bbe0bcfdd8ba75d4bfbfad4a2529e944  aging/evaluate.py
7e4c7d5cc256421cd68547821e8cd252  aging/simcheck.py
3b065fdec8334c24c82259a27c7753f2  .github/workflows/aging.yml
69601f79f72424cc121b58a1fde71dac  requirements.txt
eadbbb8ab2734ad636e1c92e341a1f2a  .github/workflows/aging-request.yml
1251b4250da12563c58725ccb2f98777  aging/report_2026.py
```

The first seven are the files of PREREG.md, unchanged. The run starts when
`aging/requests/run2026.json` is merged, in a pull request that touches nothing
above; the workflow checks this list and refuses to start once a 2026 run is
committed.
