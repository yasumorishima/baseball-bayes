"""Write development/RESULTS_2026.md and out/tracker_2026.gif from the committed
output of tracker_season.py. No number is typed by hand; the ten highest and the
ten lowest z are taken as they come (RULE_2026.md).

Usage: python development/report_2026.py
"""
import csv
import io
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
Z90 = 1.6448536269514722
JA = json.loads((HERE / "names_ja.json").read_text())
UP, DOWN, BAR, INK = "#1f7a4d", "#b8432f", "#b9c4d6", "#222222"
rows = list(csv.DictReader(open(HERE / "out" / "tracker_2026.csv", encoding="utf-8")))
cal = json.loads((HERE / "out" / "calibration_2026.json").read_text())
old = json.loads((HERE / "out" / "calibration_2025.json").read_text())
old_z = np.array([float(r["z"]) for r in csv.DictReader(open(HERE / "out" / "tracker_2025.csv", encoding="utf-8"))])


def pts(v):
    return f"{round(float(v) * 1000) + 0:+d}"


def table(sel):
    out = ["| batter | age | PA | expected | actual | z | estimate of talent moves by |", "|---|---|---|---|---|---|---|"]
    return out + [f"| {r['player_name']} | {r['age_2026']} | {r['pa_2026']} | {pts(r['expected_rel_woba'])} | "
                  f"{pts(r['actual_rel_woba'])} | {float(r['z']):+.2f} | {pts(r['talent_update'])} |" for r in sel]


def results():
    g, c2, c3, c4 = cal["groups"], cal["C2_tails"], cal["C3_playing_time"], cal["C4_carry_over"]
    ahead = [r for r in rows if float(r["z"]) > Z90]
    behind = [r for r in rows if float(r["z"]) < -Z90][::-1]
    assert (len(ahead), len(behind)) == (g["all"]["above"], g["all"]["below"]) == (c2["above"], c2["below"])
    ci = lambda d: f"{d['value']:+.3f} [{d['interval'][0]:+.3f}, {d['interval'][1]:+.3f}]"  # noqa: E731
    o = ["# Development tracker, 2026", "",
         "Written by `development/report_2026.py` from `out/calibration_2026.json` and `out/tracker_2026.csv`; "
         "rule in [RULE_2026.md](RULE_2026.md), merged before the run.", "",
         "![The ten batters furthest above and below their expected line in 2026](out/tracker_2026.gif)", "",
         "## Checks", "", "| check | result | reading |", "|---|---|---|",
         f"| **C1** spread, {g['all']['n']} batters | {g['all']['share_abs_z_gt_1645']:.1%} outside the 90% interval, sd of z "
         f"{g['all']['sd_z']:.3f} | **{'pass' if cal['C1_spread']['pass'] else 'fail'}** |",
         f"| C2 tails | {c2['above']} above, {c2['below']} below, p = {c2['p_one_sided']:.2f} | {c2['reading']} |",
         f"| C3 mean z, 30-99 PA minus 100+ PA ({c3['pa_30_99']['n']} against {c3['pa_ge_100']['n']}) | "
         f"{ci(c3['mean_z_difference'])} | {c3['reading']} |",
         f"| C4 correlation of the 2025 z with the 2026 z, {c4['n']} batters | {ci(c4['correlation'])} | {c4['reading']} |", "",
         "C3 and C4: 98.3% intervals. A pass of C1 is weak evidence, because the overall error was known before the rule. "
         f"C2 on 2025 was {int((old_z > Z90).sum())} above and {int((old_z < -Z90).sum())} below; that lean is not shown on 2026. "
         f"Both playing-time groups together: {c3['pa_30_99']['above'] + c3['pa_ge_100']['above']} above, "
         f"{c3['pa_30_99']['below'] + c3['pa_ge_100']['below']} below (no reading). C3 does not tell a slump that cost playing "
         "time from a decline before the season.", "",
         f"The {c4['n_after_above']} batters above their line in 2025 had a mean z of {c4['mean_z_after_above']:+.2f} in 2026, the "
         f"{c4['n_after_below']} below it {c4['mean_z_after_below']:+.2f} (no reading): their new line already contained 2025.", "",
         "## By group (no reading)", "", "| group | n | outside 90% | above | below | sd of z | mean z |", "|---|---|---|---|---|---|---|"]
    names = {"all": "all", "age_le_25": "age 25 or younger", "age_26_30": "age 26-30", "age_ge_31": "age 31 or older",
             "pa_100_299": "PA 100-299", "pa_ge_300": "PA 300+"}
    o += [f"| {names[k]} | {v['n']} | {v['share_abs_z_gt_1645']:.1%} | {v['above']} | {v['below']} | {v['sd_z']:.3f} | "
          f"{v['mean_z']:+.2f} |" for k, v in g.items()]
    o += [f"| all, 2025 | {old['all']['n']} | {old['all']['share_abs_z_gt_1645']:.1%} | {int((old_z > Z90).sum())} | "
          f"{int((old_z < -Z90).sum())} | {old['all']['sd_z']:.3f} | {old['all']['mean_z']:+.2f} |", "",
          "## Outside the 90% forecast", "",
          f"wOBA against the league, in points (1 pt = .001). If the model were exactly right about {g['all']['n'] * .1:.0f} batters "
          "would be here, so a name is a season outside the forecast, **not proof that the batter became better or worse**. The last "
          "column is how far the season moves the model's own estimate of his talent; the rest it takes as luck or a one-season "
          "matter. Batters without an MLB season before 2026 are not in the table.", "",
          f"### Above ({len(ahead)})", ""] + table(ahead) + ["", f"### Below ({len(behind)})", ""] + table(behind)
    (HERE / "RESULTS_2026.md").write_text("\n".join(o) + "\n")


def gif():
    sides = [("予想より打った 10 人", rows[:10], UP), ("予想より打てなかった 10 人", rows[::-1][:10], DOWN)]
    plt.rcParams["font.family"], plt.rcParams["axes.unicode_minus"] = "WenQuanYi Zen Hei", False
    ease = lambda t: 1 - (1 - t) ** 3  # noqa: E731
    steps = [(0, 1500)] + [(ease(t), 70) for t in np.linspace(0.06, 1, 16)] + [(1, 6000)]
    frames = []
    for frac, _ in steps:
        fig, axes = plt.subplots(2, 1, figsize=(10, 10.6), dpi=80)
        for ax, (title, sel, col) in zip(axes, sides):
            for i, r in enumerate(sel):
                e, a, sd = (float(r[k]) * 1000 for k in ("expected_rel_woba", "actual_rel_woba", "sd"))
                ax.plot([e - Z90 * sd, e + Z90 * sd], [i, i], color=BAR, lw=9, solid_capstyle="round", zorder=1)
                ax.plot([e, e + (a - e) * frac], [i, i], color=col, lw=2, zorder=2)
                ax.plot(e, i, "|", color=INK, ms=13, mew=2, zorder=3)
                ax.plot(e + (a - e) * frac, i, "o", color=col, mec="white", mew=1.5, ms=12, zorder=4)
                if frac == 1:
                    ax.text(a + (6 if col == UP else -6), i, f"{a - e:+.0f}", va="center", ha="left" if col == UP else "right",
                            fontsize=12, color=INK)
            ax.axvline(0, color="#888888", lw=1, zorder=0)
            ax.set_yticks(range(10), [f"{JA[r['player_name']]}（{r['age_2026']}歳・{r['pa_2026']}打席）" for r in sel], fontsize=12)
            ax.set_ylim(9.7, -0.7)
            ax.set_xlim(-175, 125)
            ax.set_xticks([-150, -100, -50, 0, 50, 100])
            ax.set_xlabel("リーグ平均との差（wOBA、1 ポイント＝ .001）", fontsize=10.5)
            ax.set_title(title, fontsize=14, color=col, loc="left")
            ax.tick_params(axis="y", length=0)
            for s in ("top", "right", "left"):
                ax.spines[s].set_visible(False)
        fig.suptitle("2026 年、予想から大きく外れた打者（幅に対して外れが大きい順）", fontsize=18, x=0.01, ha="left")
        fig.text(0.01, 0.033, "黒い線＝開幕前までの成績からの予想　薄い帯＝予想の幅（90%）　丸＝実際の 2026 年　数字＝予想との差", fontsize=11, color=INK)
        fig.text(0.01, 0.01, f"予想が正しくても、{cal['groups']['all']['n']} 人中およそ {cal['groups']['all']['n'] * .1:.0f} 人は帯の外に出ます。"
                 "実力が変わった証拠ではありません。", fontsize=11, color=INK)
        fig.tight_layout(rect=(0, 0.055, 1, 0.965))
        buf = io.BytesIO()
        fig.savefig(buf, format="png", facecolor="white")
        plt.close(fig)
        frames.append(Image.open(buf).convert("RGB"))
    pal = frames[-1].quantize(colors=64, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(HERE / "out" / "tracker_2026.gif", save_all=True, append_images=q[1:], duration=[d for _, d in steps], loop=0, optimize=True)
    return frames


if __name__ == "__main__":
    results()
    print(len(gif()), (HERE / "out" / "tracker_2026.gif").stat().st_size)
