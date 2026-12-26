"""README figures for the aging tests, drawn from the committed run outputs.

Reads results.json of the 2025 and the 2026 run (read only; never regenerated)
and writes docs/images/result_2025.png and docs/images/result_2026.png (both
seasons side by side, not pooled). Every number shown comes from those files; wOBA is shown in points (1 pt = .001), as in the GIFs.

    python docs/make_readme_figs.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams["font.family"] = "WenQuanYi Zen Hei"  # apt install fonts-wqy-zenhei
plt.rcParams["axes.unicode_minus"] = False

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "aging" / "runs" / "final-20260926T081005Z"
OUT = ROOT / "docs" / "images" / "result_2025.png"
RUN26 = ROOT / "aging" / "runs" / "final2026-20261226T002616Z"
OUT26 = ROOT / "docs" / "images" / "result_2026.png"
READ_JA = {"indistinguishable": "区別できない", "better": "良い", "worse": "悪い"}
BLUE, GREY, INK = "#3b5b92", "#9aa3ad", "#222222"


def main():
    r = json.loads((RUN / "results.json").read_text())
    sel = json.loads((RUN / "selection.json").read_text())
    assert sel["read"] == "first", "README figure assumes the first (non-fallback) fit was read"
    pts = 1000.0

    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [1, 1.25]})

    # Left: average error of each method (lower is better)
    names = [("aging", "年齢カーブあり\n（この研究のモデル）"), ("no_aging", "年齢カーブなし\n（同じモデルから\n年齢の効果を抜いたもの）"),
             ("marcel", "Marcel\n（昔からある\n簡単な予測法）")]
    vals = [r["wmae"][k] * pts for k, _ in names]
    ys = range(len(names))[::-1]
    a.barh(list(ys), vals, color=[BLUE, GREY, GREY], height=0.6)
    for y, v in zip(ys, vals):
        a.text(v + 0.3, y, f"{v:.1f}", va="center", fontsize=12, color=INK)
    a.set_yticks(list(ys), [lb for _, lb in names], fontsize=10)
    a.set_xlim(0, max(vals) * 1.25)
    a.set_xlabel("予測の平均誤差（wOBA ポイント、小さいほど良い）")
    a.set_title(f"{r['n_players']} 人の 2025 年をどれだけ外したか", fontsize=13)
    for s in ("top", "right"):
        a.spines[s].set_visible(False)

    # Right: difference with its 95% interval; an interval crossing 0 = indistinguishable
    comps = [("aging - marcel (wmae)", "年齢カーブあり 対 Marcel"),
             ("aging - no_aging (wmae)", "年齢カーブあり 対 なし")]
    for i, (k, lb) in enumerate(comps):
        c = r["comparisons"][k]
        y = len(comps) - 1 - i
        lo, hi = c["ci95"][0] * pts, c["ci95"][1] * pts
        b.plot([lo, hi], [y, y], color=BLUE, lw=4, solid_capstyle="round")
        b.plot(c["diff"] * pts, y, "o", color="white", mec=BLUE, mew=2.5, ms=11)
        b.text(c["diff"] * pts, y + 0.22, f"{c['diff'] * pts:+.2f}  [{lo:+.2f}, {hi:+.2f}]",
               ha="center", fontsize=10.5, color=INK)
        b.text(hi + 0.08, y, f"→ {READ_JA.get(c['reading'], c['reading'])}", va="center", fontsize=11.5,
               color=INK, fontweight="bold")
    b.axvline(0, color=INK, lw=1)
    b.text(0, -0.75, "0 ＝ 差なし", ha="center", fontsize=10, color=INK)
    b.set_yticks(range(len(comps))[::-1], [lb for _, lb in comps], fontsize=10.5)
    b.set_ylim(-0.9, len(comps) - 0.4)
    b.set_xlim(-2.2, 1.9)
    b.set_xlabel("誤差の差（ポイント）と 95% 区間　左ほど年齢カーブが良い")
    b.set_title("差の幅が 0 をまたぐので「区別できない」", fontsize=13)
    for s in ("top", "right", "left"):
        b.spines[s].set_visible(False)

    fig.suptitle("2025 年の予測テスト：年齢カーブのモデルは少しだけ良かったが、1 シーズン分では見分けられない差", fontsize=14.5)
    fig.text(0.01, 0.01, "出典: aging/runs/final-20260926T081005Z/results.json（事前登録した判定ルール）。"
             "1 ポイント = wOBA .001", fontsize=8.5, color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=110)
    print(OUT, OUT.stat().st_size)


def two_seasons():
    runs = {}
    for year, d in ((2025, RUN), (2026, RUN26)):
        assert json.loads((d / "selection.json").read_text())["read"] == "first"
        assert json.loads((d / "meta.json").read_text())["eval_season"] == year
        runs[year] = json.loads((d / "results.json").read_text())
    short = {"indistinguishable": "区別できない", "aging is better": "年齢カーブありが良い",
             "aging is worse": "年齢カーブありが悪い"}
    comps = [("aging - marcel (wmae)", "昔からある予測法（Marcel）と比べて"),
             ("aging - no_aging (wmae)", "年齢の影響を抜いた同じモデルと比べて")]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.3), sharex=True)
    for ax, (k, title) in zip(axes, comps):
        for y, year in ((1, 2025), (0, 2026)):
            c = runs[year]["comparisons"][k]
            lo, d, hi = c["ci95"][0] * 1000, c["diff"] * 1000, c["ci95"][1] * 1000
            col = GREY if c["reading"] == "indistinguishable" else BLUE
            ax.plot([lo, hi], [y, y], color=col, lw=5, solid_capstyle="round")
            ax.plot(d, y, "o", color="white", mec=col, mew=2.5, ms=11)
            ax.text(d, y + 0.2, f"{d:+.2f}  [{lo:+.2f}, {hi:+.2f}]", ha="center", fontsize=10.5, color=INK, bbox=dict(fc="white", ec="none", pad=1.5))
            ax.text(d, y - 0.33, short[c["reading"]], ha="center", fontsize=12, color=INK, bbox=dict(fc="white", ec="none", pad=1.5))
        ax.axvline(0, color=INK, lw=1)
        ax.set_yticks([1, 0], [f"{y} 年\n（{runs[y]['n_players']} 人）" for y in (2025, 2026)], fontsize=11)
        ax.set_ylim(-0.65, 1.5)
        ax.set_xlim(-2.4, 1.4)
        ax.set_xlabel("0 ＝ 差なし。左へ行くほど、年齢カーブありの外れが小さい（良い）", fontsize=10)
        ax.set_title(title, fontsize=13)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
    fig.suptitle("2 年続けて試した結果：年齢を考えると当たりやすく（2026 年）、昔からの方法との差は 2 年とも見分けられない", fontsize=14)
    fig.text(0.01, 0.01, "予測の平均誤差の差（1 ポイント = wOBA .001）と 95% 区間。2 年分は合算していません。"
             "出典: aging/runs/ の results.json（事前登録した判定ルール）", fontsize=8.5, color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(OUT26, dpi=110)
    print(OUT26, OUT26.stat().st_size)


if __name__ == "__main__":
    main()
    two_seasons()
