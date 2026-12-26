# CLAUDE.md — baseball-bayes

Working rules for Claude Code (cloud or local). This file is the source of truth for this project; the owner's local notes are not visible to cloud sessions.

## Session protocol (cloud)
This project is worked on in Claude Code cloud. The owner starts a session with just 「続き」/「つづきから」.
1. Read this file first, then `aging/PREREG.md`, `aging/RESULTS.md` and `development/README.md`. Start from the first unchecked item in "Next tasks".
2. Before ending, record what you did and what comes next **in this file** (update "Next tasks" and add a dated line to "Progress log"). This file is the only memory that survives between cloud sessions.
3. Cloud can push only its session branch: open a PR to `main` and merge it yourself (own repo) so the next session sees the update. Report the merged commit.
4. Write replies to the owner in Japanese (です/ます). Do not claim anything you did not run in this session; give run ids / commits / numbers only as read from a tool result.

## Progress log
- 2026-09-26: aging test pre-registered (`03ba907`) after 10 rehearsals; final run `36228633245` (train <= 2024, project 2025): H1 aging−marcel MAE −0.00067 [−0.00168, +0.00033], H2 aging−no_aging −0.00071 [−0.00143, +0.00002] — both **indistinguishable**. Development tracker on 2025 (rule written before the run but committed with the script and output): 10.2% outside the 90% interval, sd(z) 0.975, upper tail heavier (6.8% vs 3.4%).
- 2026-10-08: GIFs for the curve and the tracker (PR #1–#3); the GIF gate found two wrong medians in RESULTS.md (33: −0.019, 40: −0.073), corrected with a note. README states only the aging test is pre-registered (PR #4).
- 2026-10-23 (local, migration prep): a fresh clone reproduced the final run's `eval.json` and `meta.json` byte-for-byte from HF `7746d62`; the 7 frozen md5s in PREREG.md match `main`. HF marts `deaeb85b8601c64981cd2082d06941f2d20f5f3f` (2026-10-19) hold a complete 2026 (`is_partial` false, 662 rows, 183,849 PA; at `7746d62` 2026 was partial). Seasons <= 2025 differ between the two revisions in 1 row (season 2016). `prepare.py <deaeb85> … 2025 2026` gives N 7,049 / 1,748 players / M 411; the 2026 values were not opened. Added `.github/workflows/aging-request.yml` (not run yet; fails closed until `aging/PREREG_2026.md` exists).
- 2026-11-23 (cloud): added "Evaluation practice (評価の作法, 2026-11 addition)" from Anthropic "Building strong safety evaluations" (owner: 「今後の評価の糧にしたい」); no other section changed. Same addition made in mlb-win-probability, npb-foreign-statcast, baseball-bayes, npb-prediction, mlb-data-pipeline, jev-baseball (mlb-pitch-forecast is not attached to this session).
- 2026-12-03 (cloud, owner: 「各レポジトリ、非エンジニアでも分かるように…」): README got a plain-Japanese 「ひと目でわかる」 section at the top (question, aging curve, 2025 result "区別できない" in words, a Mermaid flow), the two existing GIFs moved there with Japanese captions (files unchanged), and a new figure `docs/images/result_2025.png` (MAE of the three arms + H1/H2 intervals) drawn by `docs/make_readme_figs.py` from `aging/runs/final-20260926T081005Z/results.json` (read only). No frozen file, workflow or run output touched.
- 2026-12-26 (cloud, owner: 「はい、年齢曲線の答え合わせを進めて」): **2026 replication done.** Rules frozen in PR #8 (`f8fe98b`) after an Opus review (no blocking finding, 8 points checked and applied), run started by PR #9 (`442f06d`), GitHub Actions run `51869943155`, both fits valid at the first try. H1 aging - marcel -0.00033 [-0.00136, +0.00071] **indistinguishable**; H2 aging - no_aging -0.00126 [-0.00201, -0.00054] **aging is better** (2025: both indistinguishable). 411 batters; not pooled. Descriptive: the lead over Marcel sits among batters with 100-299 PA in both seasons, none from 300 PA; the aging term helps most from age 31; the curve is unchanged. `RESULTS_2026.md` is written by `aging/report_2026.py`, the README figure by `docs/make_readme_figs.py`.
- 2026-12-26 (cloud, owner: 「はい、伸びた打者・落ちた打者の分析を進めて」): **development tracker on 2026 done.** Rule and script merged first (PR #11, `b23910d`) after an Opus review (nothing blocking, 10 points applied), run once in cloud. C1 pass (9.7%, sd 0.996); C2 21 above / 19 below "not shown", so the 2025 lean (28 / 14) did not come back; C3 30-99 PA lower (-0.54 [-0.80, -0.29]); C4 2025 z against 2026 z +0.004 [-0.128, +0.136] indistinguishable. `development/report_2026.py` writes `RESULTS_2026.md` and the GIF; `names_ja.json` = Japanese names of the 20 batters shown (10 of them written by hand). Next: task 6 only with the owner's go-ahead and a new PREREG.

## What this is
Bayesian models for MLB batters, written in Stan, run on GitHub Actions, inputs from the HF dataset `yasumorishima/mlb-stats` (`marts/mart_batter_season.parquet`, built by `yasumorishima/mlb-data-pipeline`).
- `aging/`: state-space aging curve (talent integrated out by a Kalman filter) vs Marcel vs the same model without aging drift; next-season relative wOBA, PA-weighted MAE. Pre-registered.
- `development/`: per-batter z = (actual − expected) / predictive sd, using the final fit's parameters. Not pre-registered (see its README).

## Non-negotiable discipline
1. **Pre-register, then run once.** Question, data revision, models, metric and the reading of every outcome are committed (merged to `main`) before any fit that is scored. A gap found before the run goes into an "Amendments" section before the run; the first run is always reported.
2. **Frozen = md5.** `aging/PREREG.md` lists 7 files frozen at `4026649`. Never edit them: `aging/prepare.py`, `aging/aging.stan`, `aging/fit.py`, `aging/evaluate.py`, `aging/simcheck.py`, `.github/workflows/aging.yml`, `requirements.txt`. A new test reuses them byte-for-byte or adds new files with their own md5 list. Never regenerate `aging/runs/*` or `development/out/*_2025.*`.
3. **Readings are fixed:** interval entirely below 0 = better, entirely above = worse, otherwise **indistinguishable**. A favourable point estimate is not a win; an interval end of +0.00002 is still "includes 0". Do not reread or re-threshold after seeing numbers.
4. **Pin the input.** Use a 40-hex HF commit, never `main` (the weekly refresh changes it). The DATASET_REVISION goes in the workflow and in the PREREG.
5. **Do not look at the target season's values before the freeze.** Counts (rows, players, M) are fine; wOBA of the evaluation season is not.
6. **Write a rule before the script that it judges, in its own merged commit** (the 2025 tracker rule arrived in the same commit as its output; the repo cannot prove the order — don't repeat).
7. Code that produces a result gets an independent review (Opus subagent) before it runs; verify every review claim against the code/data before accepting it. Numbers in RESULTS/README are checked by a script against the run's JSON, not copied by hand.
8. Report nulls as facts; no "ceiling / limit / nothing left" framing. One season, one league, one statistic: do not generalise to NPB or other targets.
9. Do not suggest writing a blog post as the next step; the next step is the next analysis.

## Evaluation practice (評価の作法, 2026-11 addition)
Lessons taken from Anthropic, "Building strong safety evaluations" (2026-11-13), kept only where they change what the next evaluation here does; rules above that already cover a point are not repeated.
- **Report every slice, changed or not:** PA band (100–299 / 300+) and age band, next to the headline H1/H2, including slices where nothing moved. Slice readings are descriptive unless the PREREG makes them decisions; if it does, it declares the correction for two hypotheses × slices.
- **Write the construct before data** (what "better aging" means for next-season relative wOBA) and keep a do-nothing arm in every new test (Marcel / no-drift already play this role; keep them).
- **A surprising number is a harness suspect first:** re-check `prepare.py` counts, the revision and `selection.json` before any reading.
- **Configuration:** a result row carries data revision, code commit, CmdStan / package versions and run id; numbers that differ in more than one of these are not compared directly (2025 vs 2026 is shown side by side, not tested).

## Next tasks (in order)
1.-4. **DONE 2026-12-26, never re-run: the 2026 replication** (`aging/PREREG_2026.md`, run `51869943155`, `aging/RESULTS_2026.md`, README). The workflow refuses another run while `aging/runs/final2026-*` exists; never delete it. The files in the md5 list of `PREREG_2026.md` (also `aging/report_2026.py`) stay as they are.
5. **DONE 2026-12-26, never re-run: development tracker on 2026** (`development/RULE_2026.md`, `tracker_season.py` frozen by md5, `RESULTS_2026.md`). The script refuses to overwrite `out/calibration_2026.json`; never delete it.
6. Later, each with a new PREREG: a target that transfers more (K%, BB%), or AAA batters (Savant `minors=true&hfLevel=AAA|` — without it Savant silently returns MLB data).

## Compute
- Stan fits run on GitHub-hosted `ubuntu-latest` via the workflow (CmdStan 2.40.0 cached; ~3 min per fit on the rehearsals, job limit 300 min). Prefer this: the run id and code commit are recorded in `run.json`, which is the public proof.
- In the cloud container, only light work: `prepare.py` (duckdb only) and numpy scripts. Installing CmdStan here would need `github.com` release downloads and a compile; do not use it for scored runs.

## Data access (cloud network allowlist)
- `huggingface.co` and **`us.aws.cdn.hf.co`** (the parquet `resolve/<rev>/…` redirects there, checked 2026-10-23). Python packages from PyPI (`requirements.txt`: cmdstanpy 1.3.0, duckdb 1.5.5, numpy 2.4.6, pandas 3.0.6; Python 3.11).
- `baseballsavant.mlb.com` only for task 6.
- No secrets are used by this repo (the workflow uses the default `GITHUB_TOKEN`).

## Credits
Data: MLB Advanced Media (Baseball Savant, MLB Stats API) via `yasumorishima/mlb-data-pipeline` → HF `yasumorishima/mlb-stats`. Marcel: Tom Tango.

## 一時ファイルの置き方（2026-12-20）

- 一時ファイル（確認用スクリプト・画面写真・ログ・PR の本文の下書き）はリポジトリに置かず、セッションの一時フォルダ（クラウドは scratchpad、ローカルは決めた作業用フォルダ）に置く。
- 一時フォルダの直下にはファイルを置かない。`tasks/<作業名>/` を作り、その中だけに置く。何度も使う道具は `bin/`、終わった作業は `archive/` に移す。
- 一時フォルダの `README.md` にこの決まりを書いておき、作業の前に読む。

## 確認の量とレビュー（2026-12-23）

- このリポジトリに別の決まりがあるときは、そちらを優先する。
- 変えた所のテストを 1 回、最後に全体を 1 回。通ったテストの走らせ直しや、頼まれていない新旧の速度比較はしない。再現しにくいバグ、DB の移行、本番・認証が絡む変更、研究の測定は、必要なだけ確かめる。
- レビュー（サブエージェント・ほかのセッション・CodeRabbit）の意見は、実コード・実データで確かめてから採るか決める。反対されただけで止まらない。
- 人に見せる図・ページ・動画は、作っていないサブエージェントに厳しく見てもらって直す（最大 2 回）。渡すときに、弱い所と確かめられなかった所を書く。

## 頼み方と確かめ方（2026-12-24）

- このリポジトリに別の決まりがあるときは、そちらを優先する。凍結した研究のコードや事前登録の手順は変えない。
- サブエージェントや定期実行に頼むときは、結果・範囲・根拠にするデータ・終わりの条件を書く。細かい手順は、外すと壊れるものだけ書く。
- 画面やアプリを変えたら、テストだけで済ませず、実際に動かして結果を見る。起動や確認に手間がかかるなら、動かして確かめた手順・操作の流れ・合格の条件・証拠の出し方を `.claude/skills/verify/SKILL.md` に残す（鍵や個人情報は書かない）。
- 速さや大きさを直すときは、先に数値の目標を決め、測って直すのを繰り返す。
- 判断を誤ったら、何を知っていれば正しくできたかを考え、このリポジトリの文書に足す。
