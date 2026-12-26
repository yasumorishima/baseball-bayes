"""Write aging/RESULTS_2026.md from one run directory. No number is typed by hand.

Frozen with PREREG_2026.md before the 2026 run. Nothing here decides a reading:
H1 and H2 are copied from results.json (evaluate.py). The main table is recomputed
from eval.json and the fits and must equal results.json, or nothing is written.

Usage: python aging/report_2026.py <run dir> [<out file>]
"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from evaluate import BOOT, SEED, wmae, wrmse  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
RUN_2025 = HERE / "runs" / "final-20260926T081005Z"
ARMS = ("aging", "no_aging", "marcel")
SLICES = (("PA 100-299", lambda e: e["pa"] < 300), ("PA 300+", lambda e: e["pa"] >= 300),
          ("age 26 or younger", lambda e: e["age"] <= 26), ("age 27-30", lambda e: 27 <= e["age"] <= 30),
          ("age 31 or older", lambda e: e["age"] >= 31))


def load(d):
    d = pathlib.Path(d)
    rd = lambda n: json.loads((d / n).read_text())  # noqa: E731
    ev, res, sel = rd("eval.json"), rd("results.json"), rd("selection.json")
    suffix = {"first": "", "fallback": "_fallback"}[sel["read"]]
    fits = {k: rd(f"fit_{k}{suffix}.json") for k in ("aging", "no_aging")}
    ok = {"marcel": True, **{k: f["diagnostics"]["valid"] for k, f in fits.items()}}
    y = np.array([e["target"] for e in ev])
    w = np.array([e["pa"] for e in ev], dtype=float)
    pred = {**{k: np.array(f["pred_mean"]) for k, f in fits.items()},
            "marcel": np.array([e["marcel"] for e in ev])}
    err = {k: p - y for k, p in pred.items() if ok[k]}
    for k, e in err.items():
        for name, fn in (("wmae", wmae), ("wrmse", wrmse)):
            if abs(fn(e, w) - res[name][k]) > 1e-12:
                raise SystemExit(f"{d}: {k} {name} does not match results.json")
    return dict(ev=ev, res=res, sel=sel, fits=fits, w=w, y=y, err=err, run=rd("run.json"), meta=rd("meta.json"), dir=d)


def diff(r, a, b, mask):
    """Paired bootstrap inside the slice: difference of the PA-weighted MAE, 95% interval."""
    if a not in r["err"] or b not in r["err"]:
        return "no valid fit"
    ea, eb, w = r["err"][a][mask], r["err"][b][mask], r["w"][mask]
    idx = np.random.default_rng(SEED).integers(0, len(w), size=(BOOT, len(w)))
    lo, hi = np.quantile(wmae(ea[idx], w[idx]) - wmae(eb[idx], w[idx]), [0.025, 0.975])
    return f"{wmae(ea, w) - wmae(eb, w):+.5f} [{lo:+.5f}, {hi:+.5f}]"


def comparison(r, a, b, metric):
    c = r["res"]["comparisons"][f"{a} - {b} ({metric})"]
    if "diff" not in c:
        return f"– | – | {c['reading']}"
    return f"{c['diff']:+.5f} | [{c['ci95'][0]:+.5f}, {c['ci95'][1]:+.5f}] | {c['reading']}"


def report(run_dir):
    r, old = load(run_dir), load(RUN_2025)
    year = r["meta"]["eval_season"]
    out = [f"# Result: {year} replication", "",
           "Written by `aging/report_2026.py` from the run's files; rules in [PREREG_2026.md](PREREG_2026.md).", "",
           f"Run [{r['run']['run_id']}](https://github.com/yasumorishima/baseball-bayes/actions/runs/{r['run']['run_id']}), "
           f"code `{r['run']['code_commit'][:7]}`, data `yasumorishima/mlb-stats@{r['run']['input_dataset_revision'][:7]}`, "
           f"files [`{r['dir'].name}/`](runs/{r['dir'].name}/).", "",
           f"Fits read: the {r['sel']['read']} pair.", "",
           "| fit | valid | divergences | tree-depth hits | max R-hat | min bulk ESS | NaN diagnostics |", "|---|---|---|---|---|---|---|"]
    diags = r["res"]["diagnostics"]
    rows = [(k, diags[k]) for k in ("aging", "no_aging")]
    rows += [(f"{k}, first run (not read)", v) for k, v in diags.get("first_run", {}).items()]
    out += [f"| {k} | {'yes' if v['valid'] else 'no'} | {v['divergences']} | {v['max_treedepth_hits']} | "
            f"{v['max_rhat']:.4f} | {v['min_ess_bulk']:,.0f} | {v['nan_diagnostic_varying']} |" for k, v in rows]
    out += ["", "## Readings (as pre-registered)", "",
            f"{len(r['w'])} batters with PA >= 100 in {year}, {r['w'].sum():,.0f} PA. Relative wOBA, PA-weighted MAE.", "",
            "| comparison | season | MAE difference | 95% interval | reading |", "|---|---|---|---|---|"]
    for h, a, b in (("H1", "aging", "marcel"), ("H2", "aging", "no_aging")):
        out.append(f"| **{h}** {a} - {b} | **{year}** | {comparison(r, a, b, 'wmae')} |")
        out.append(f"| {a} - {b} | 2025, already published | {comparison(old, a, b, 'wmae')} |")
    out += ["", "The two seasons are shown side by side; their difference is not tested and they are not pooled.", "",
            "Co-metric, RMSE (no decision):", "", "| comparison | RMSE difference | 95% interval | interval against 0 |", "|---|---|---|---|"]
    out += [f"| {a} - {b} | {comparison(r, a, b, 'wrmse')} |" for a, b in (("aging", "marcel"), ("aging", "no_aging"))]
    out += ["", "## Every model (descriptive)", "",
            "Bias = PA-weighted mean of forecast minus actual. League average = every batter forecast at 0.", "",
            f"| model | MAE {year} | RMSE {year} | bias {year} | MAE 2025 | bias 2025 |", "|---|---|---|---|---|---|"]
    for k in ARMS + ("league average",):
        cell = []
        for s in (r, old):
            e = -s["y"] if k == "league average" else s["err"].get(k)
            cell.append(["no valid fit"] * 3 if e is None else
                        [f"{wmae(e, s['w']):.5f}", f"{wrmse(e, s['w']):.5f}", f"{np.sum(e * s['w']) / s['w'].sum():+.5f}"])
        out.append(f"| {k} | {' | '.join(cell[0])} | {cell[1][0]} | {cell[1][2]} |")
    out += ["", "## Slices (descriptive, no reading)", "",
            "MAE difference with a 95% interval, not corrected for looking at five slices twice.", "",
            f"| slice | batters {year} | aging - marcel {year} | aging - no_aging {year} | aging - marcel 2025 | aging - no_aging 2025 |",
            "|---|---|---|---|---|---|"]
    for name, f in SLICES:
        m, mo = (np.array([bool(f(e)) for e in s["ev"]]) for s in (r, old))
        out.append(f"| {name} | {m.sum()} | " + " | ".join(
            diff(s, "aging", b, k) for s, k in ((r, m), (old, mo)) for b in ("marcel", "no_aging")) + " |")
    out += ["", "## Aging curve (descriptive)", "",
            "Relative wOBA against the peak, posterior median [90% band]. The training seasons overlap: "
            f"{year} adds one season to the ten of the 2025 test.", "",
            "| age | trained to " + str(r["meta"]["train_end"]) + " | trained to 2024 |", "|---|---|---|"]

    def at(s, age):
        f = s["fits"]["aging"]
        i = f["ages"].index(age)
        return f"{f['curve']['0.5'][i]:+.3f} [{f['curve']['0.05'][i]:+.3f}, {f['curve']['0.95'][i]:+.3f}]"

    if "aging" in r["err"]:
        out += [f"| {a} | {at(r, a)} | {at(old, a)} |" for a in (21, 24, 27, 30, 33, 36, 40)]
        for s, label in ((r, r["meta"]["train_end"]), (old, 2024)):
            c = s["fits"]["aging"]["peak_age_counts_21_40"]
            top = sorted(c.items(), key=lambda t: -t[1])[:3]
            out += ["", f"Peak age, trained to {label}: " + ", ".join(f"{a} ({n / sum(c.values()):.2f})" for a, n in top)
                    + f"; maximum outside 21-40 in {s['fits']['aging']['share_global_peak_outside_21_40']:.1%} of draws."]
    else:
        out.append("| - | no valid fit | |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    text = report(sys.argv[1])
    pathlib.Path(sys.argv[2] if len(sys.argv) == 3 else HERE / "RESULTS_2026.md").write_text(text)
    print(text)
