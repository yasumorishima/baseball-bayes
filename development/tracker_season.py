"""Development tracker for one season, with the checks of RULE_2026.md.

Same filter, parameters and z as tracker.py (which stays as it is), with the
season as an argument, the fit pair named by selection.json, and the prepared
evaluation table checked against the run's. Adds, per batter, talent_update: how
far the new season moves the model's estimate of his talent (Kalman update), and
the checks C1-C4. Refuses to overwrite an existing output.

Usage: python tracker_season.py <prepared dir> <final run dir> <mart_batter_season parquet>
                                <out dir> [<tracker csv of the season before>]
"""
import csv
import json
import pathlib
import sys
from math import comb

import duckdb
import numpy as np

Z90 = 1.6448536269514722
WIDE_MIN_PA = 30             # C3: batters with 30-99 PA against those with 100 or more
SEED, BOOT = 20260926, 10000
ALPHA = 0.05 / 3             # C2-C4 are three secondary checks (Bonferroni)


def filter_training(d, p, cum):
    """Kalman filter of aging.stan through every training row (as in tracker.py)."""
    mf, vf = np.empty(d["N"]), np.empty(d["N"])
    m = v = 0.0
    for n in range(d["N"]):
        if d["is_first"][n]:
            m = p["mu_entry"] + p["b_entry"] * d["entry_age_c"][n]
            v = p["sd_entry"] ** 2
        else:
            if d["years"][n] != d["age_idx"][n] - d["prev_age_idx"][n]:
                raise SystemExit(f"row {n}: years != age difference")
            m += cum[d["age_idx"][n] - 1] - cum[d["prev_age_idx"][n] - 1]
            v += p["sd_step"] ** 2 * d["years"][n]
        g = v / (v + p["sigma_pa"] ** 2 / d["pa"][n] + p["tau"] ** 2)
        m += g * (d["y"][n] - m)
        v *= 1 - g
        mf[n], vf[n] = m, v
    return mf, vf


def boot(stat, *groups):
    """Point, and the interval at the level of the secondary checks."""
    rng = np.random.default_rng(SEED)
    draws = np.array([stat(*(g[rng.integers(0, len(g), len(g))] for g in groups)) for _ in range(BOOT)])
    lo, hi = np.quantile(draws, [ALPHA / 2, 1 - ALPHA / 2])
    return {"value": float(stat(*groups)), "interval": [float(lo), float(hi)], "level": 1 - ALPHA}


def spread(z):
    return {"n": int(len(z)), "share_abs_z_gt_1645": float(np.mean(np.abs(z) > Z90)),
            "sd_z": float(np.std(z, ddof=1)), "mean_z": float(np.mean(z)),
            "above": int(np.sum(z > Z90)), "below": int(np.sum(z < -Z90))}


def main(prep_dir, run_dir, mart, out_dir, prev_csv=None):
    prep, run, out = pathlib.Path(prep_dir), pathlib.Path(run_dir), pathlib.Path(out_dir)
    d = json.loads((prep / "stan_data.json").read_text())
    ev = json.loads((prep / "eval.json").read_text())
    meta = json.loads((prep / "meta.json").read_text())
    season, train_end = meta["eval_season"], meta["train_end"]
    if (out / f"calibration_{season}.json").exists():
        raise SystemExit(f"{season} is already in {out}; the tracker runs once")
    ref = json.loads((run / "eval.json").read_text())
    if len(ev) != len(ref) or any(a.keys() != b.keys() or any(
            (abs(a[k] - b[k]) > 1e-12 if isinstance(a[k], float) else a[k] != b[k]) for k in a) for a, b in zip(ev, ref)):
        raise SystemExit("prepared eval.json differs from the final run's")
    suffix = {"first": "", "fallback": "_fallback"}[json.loads((run / "selection.json").read_text())["read"]]
    f = json.loads((run / f"fit_aging{suffix}.json").read_text())
    if not f["diagnostics"]["valid"]:
        raise SystemExit("the aging fit that is read is not valid")
    p = {k: f[k]["mean"] for k in ("mu_entry", "b_entry", "sd_entry", "sd_step", "sigma_pa", "tau")}
    cum = np.array(f["curve"]["0.5"])
    mf, vf = filter_training(d, p, cum)

    def project(n, age_idx, pa):
        gap = age_idx - d["age_idx"][n]
        exp_ = mf[n] + cum[age_idx - 1] - cum[d["age_idx"][n] - 1]
        v_talent = vf[n] + p["sd_step"] ** 2 * gap
        return gap, exp_, v_talent, p["tau"] ** 2 + p["sigma_pa"] ** 2 / pa

    rows = []
    for j, e in enumerate(ev):
        gap, exp_, vt, vn = project(e["last_obs"] - 1, e["target_age_idx"], e["pa"])
        sd = float(np.sqrt(vt + vn + f["pred_sd"][j] ** 2))
        rows.append({"player_id": e["player_id"], "player_name": e["player_name"], f"age_{season}": e["age"],
                     f"pa_{season}": e["pa"], "seasons_since_last": int(gap), "expected_rel_woba": round(float(exp_), 4),
                     "actual_rel_woba": round(e["target"], 4), "sd": round(sd, 4),
                     "z": round(float((e["target"] - exp_) / sd), 3), "stan_pred_mean": round(f["pred_mean"][j], 4),
                     "talent_update": round(float(vt / (vt + vn) * (e["target"] - exp_)), 4)})
    z = np.array([r["z"] for r in rows])
    age, pa = (np.array([r[f"{k}_{season}"] for r in rows]) for k in ("age", "pa"))
    a = spread(z)
    res = {"season": season, "fit_read": suffix or "first", "params": p,
           "max_abs_plugin_minus_stan_mean": max(abs(r["expected_rel_woba"] - r["stan_pred_mean"]) for r in rows),
           "groups": {"all": a, "age_le_25": spread(z[age <= 25]), "age_26_30": spread(z[(age >= 26) & (age <= 30)]),
                      "age_ge_31": spread(z[age >= 31]), "pa_100_299": spread(z[pa < 300]), "pa_ge_300": spread(z[pa >= 300])},
           "C1_spread": {"pass": bool(0.07 <= a["share_abs_z_gt_1645"] <= 0.13 and 0.90 <= a["sd_z"] <= 1.10)}}

    # C2: among the batters outside the 90% interval, more above than below? One-sided exact binomial.
    k, n = a["above"], a["above"] + a["below"]
    pval = sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n
    res["C2_tails"] = {"above": k, "below": n - k, "p_one_sided": pval, "threshold": ALPHA,
                       "reading": "more above than below" if pval < ALPHA else "not shown"}

    # C3: batters with 30-99 PA against 100+, both without the posterior sd of the projection (Stan gave none for the first)
    con = duckdb.connect()
    con.execute("create table b as select * from read_parquet(?) where primary_position <> 'P'", [str(mart)])
    con.execute("create table lg as select season, sum(woba * pa) / sum(pa) as lg_woba from b group by season")
    q = "select b.player_id, b.season, b.age, b.pa, b.woba - lg.lg_woba from b join lg using (season) where "
    train = con.execute(q + "b.season <= ? order by b.player_id, b.season", [train_end]).fetchall()
    if len(train) != d["N"] or any(abs(r[4] - y) > 1e-12 or r[3] != w for r, y, w in zip(train, d["y"], d["pa"])):
        raise SystemExit("training rows do not line up with stan_data.json")
    last = {r[0]: i for i, r in enumerate(train)}
    z0 = {"wide": [], "main": []}
    for pid, _, ag, w, y in con.execute(q + "b.season = ? and b.pa >= ? order by b.player_id", [season, WIDE_MIN_PA]).fetchall():
        if pid in last:
            if not 1 <= ag - meta["a_min"] + 1 <= len(cum) or ag - train[last[pid]][2] != season - train[last[pid]][1]:
                raise SystemExit(f"{pid}: age outside the curve or not in step with the season")
            _, exp_, vt, vn = project(last[pid], ag - meta["a_min"] + 1, w)
            z0["main" if w >= 100 else "wide"].append((y - exp_) / np.sqrt(vt + vn))
    wide, main_ = np.array(z0["wide"]), np.array(z0["main"])
    if len(main_) != len(ev):
        raise SystemExit("the 100+ PA group is not the evaluation set")
    c3 = boot(lambda x, y: x.mean() - y.mean(), wide, main_)
    lo, hi = c3["interval"]
    res["C3_playing_time"] = {"pa_30_99": spread(wide), "pa_ge_100": spread(main_), "mean_z_difference": c3,
                              "reading": "lower with little playing time" if hi < 0 else
                              "higher with little playing time" if lo > 0 else "indistinguishable"}

    # C4: does last season's z carry on into this season's?
    if prev_csv:
        before = {int(r["player_id"]): float(r["z"]) for r in csv.DictReader(open(prev_csv, encoding="utf-8"))}
        pair = np.array([(before[r["player_id"]], r["z"]) for r in rows if r["player_id"] in before])
        c4 = boot(lambda x: np.corrcoef(x.T)[0, 1], pair)
        lo, hi = c4["interval"]
        res["C4_carry_over"] = {"n": len(pair), "correlation": c4,
                                "mean_z_after_above": float(pair[pair[:, 0] > Z90, 1].mean()),
                                "n_after_above": int(np.sum(pair[:, 0] > Z90)),
                                "mean_z_after_below": float(pair[pair[:, 0] < -Z90, 1].mean()),
                                "n_after_below": int(np.sum(pair[:, 0] < -Z90)),
                                "reading": "carries on" if lo > 0 else "is given back" if hi < 0 else "indistinguishable"}
    out.mkdir(parents=True, exist_ok=True)
    rows.sort(key=lambda r: -r["z"])
    with open(out / f"tracker_{season}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (out / f"calibration_{season}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    if len(sys.argv) not in (5, 6):
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
