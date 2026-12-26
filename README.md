# baseball-bayes

## ひと目でわかる

**何を調べた？** 打者は何歳ごろに一番よく打ち、そのあとどれくらい落ちていくのか（**年齢カーブ**）。そして、その年齢カーブを使うと「来年の打撃成績」の予測は、昔からある簡単な予測法（**Marcel**：過去 3 年の成績を重み付きで平均し、リーグ平均に少し寄せ、年齢で少し補正する方法）より当たるのか。

打撃成績の物差しは **wOBA**（出塁・長打をまとめて 1 つの数字にした打撃の総合指標）。下の図では「1 ポイント＝ wOBA .001」で表しています。

**わかったこと**
- MLB の打者は **26〜27 歳がピーク**。36 歳では約 40 ポイント、40 歳では約 73 ポイント下がります（2015〜2024 年の打者から推定）。
- 同じテストを 2025 年と 2026 年の 2 回行いました（どちらも、決まりを先に公開してから 1 回だけ採点）。
  - **年齢の影響を入れる意味はあるか**：2025 年は「区別できない」、2026 年は **「年齢カーブありが良い」**。
  - **昔からある Marcel より当たるか**：**2 年とも「区別できない」**。Marcel にも簡単な年齢の補正が入っています。
- 2026 年の外れ方の平均は、年齢カーブあり 25.9、Marcel 26.2、年齢カーブなし 27.1 ポイント。全員を「リーグ平均」と予測すると 27.7 です。
- 2025 年のテストの詳しい読み方：年齢カーブのモデルの外れ方は Marcel よりわずかに小さかったものの、その差は 1 シーズン（410 人）のデータで見分けられる大きさではなく、前もって決めたルールどおり **「区別できない」** と判定しました（「差がない」と言い切るものではありません）。

![MLB の打者の年齢カーブを 20 歳から 40 歳まで 1 歳ずつ描くアニメーション](aging/curve.gif)

*年齢カーブ：線はいちばんありそうな値、帯は 90% の幅。ピーク（26〜27 歳）を 0 として、各年齢でどれだけ下がるかを表します。*

![2025 年と 2026 年のテストの結果：年齢カーブありと他の 2 つの方法の、外れ方の差と 95% 区間](docs/images/result_2026.png)

*2 年分のテスト。丸が差、横線がその 95% 区間。横線が 0 をまたぐと「区別できない」。2 年分は合算せず並べているだけで、2 つのテストは学習に使った年も選手も多くが重なるため、独立した 2 回の確認ではありません。2026 年の結果は [aging/RESULTS_2026.md](aging/RESULTS_2026.md)。*

![2025 年の予測テストの結果：3 つの方法の平均誤差と、その差の 95% 区間](docs/images/result_2025.png)

*2025 年の予測テスト。左：3 つの方法の平均の外れ方（小さいほど良い）。右：年齢カーブありとの差。横線（95% 区間）が 0 をまたいでいるので、どちらも「区別できない」。図は [`docs/make_readme_figs.py`](docs/make_readme_figs.py) がテスト本番の出力 [`results.json`](aging/runs/final-20260926T081005Z/results.json) から描いています。*

**2026 年に予想より伸びた打者・落ちた打者**

![2026 年に予想から最も大きく外れた 10 人ずつ。丸が予想から実際の成績へ動くアニメーション](development/out/tracker_2026.gif)

*開幕前までの成績から「このくらい打つはず」と予想し、実際の 2026 年と比べました。ここに名前があっても、実力が変わった証拠ではありません。予想が正しくても、411 人中およそ 41 人は幅の外に出ます（実際は 40 人）。外れた 40 人全員の表は [development/RESULTS_2026.md](development/RESULTS_2026.md)。2026 年が MLB 1 年目の打者は、予想の元になる成績がないので入っていません。*

- **予想の幅はほぼ狙いどおり**：90% の幅の外に出た打者は 9.7% でした。
- **2025 年に予想を上回った打者が、2026 年も上回るとは言えませんでした**：モデルが 2025 年の伸びを、もう予想に入れているためと考えられます。
- **出番の少ない打者（30〜99 打席）は、予想より低め**でした。不調で出番が減ったのか、前から力が落ちていたのかは、この分析では分かりません。

![4 人の若手打者について、モデルが 2024 年までに引いた線と 2025 年の実際](development/out/tracker_2025.gif)

*2025 年版（判定の決まりを先に公開したことは示せない分析）：25 歳以下の 4 人について、モデルが 2024 年まで引いてきた「この選手ならこのくらい」という線と、2025 年の実際。縦の棒は 90% の予測幅。Perdomo と Turang は棒より上（予想以上）、Harris II と Peraza は棒より下（予想以下）でした。*

**流れ**

```mermaid
flowchart TD
    A["📦 打者ごとの年度別成績<br/>（mlb-data-pipeline が公開している<br/>Hugging Face のデータ）"] --> B["🧮 Stan で年齢カーブを推定<br/>（GitHub Actions で実行）"]
    B --> C["🔮 翌年の wOBA を予測<br/>（2025 年・2026 年。前の年までのデータだけ使用）"]
    C --> D["⚖️ 実際の成績と比べて<br/>Marcel・年齢カーブなしと勝負"]
    D --> E["📝 事前に決めたルールで判定<br/>（良い／悪い／区別できない）"]
```

テストの問い・データ・物差し・判定ルールは、最初の本番の計算より前に [aging/PREREG.md](aging/PREREG.md) として公開（事前登録）しています。結果の詳細は [aging/RESULTS.md](aging/RESULTS.md)。2026 年のテストの決まりは [aging/PREREG_2026.md](aging/PREREG_2026.md)、結果は [aging/RESULTS_2026.md](aging/RESULTS_2026.md)。

---

Bayesian models for baseball data, written in Stan and run on GitHub Actions
(free for public repositories). Inputs are the analysis marts published by
[mlb-data-pipeline](https://github.com/yasumorishima/mlb-data-pipeline) to
[yasumorishima/mlb-stats](https://huggingface.co/datasets/yasumorishima/mlb-stats/tree/main/marts).

| Model | What it asks | Status |
| --- | --- | --- |
| [aging/](aging/) | Does a dynamic hierarchical aging curve project next-season wOBA better than Marcel? | [pre-registered](aging/PREREG.md), [result](aging/RESULTS.md): vs Marcel and vs no aging both **indistinguishable** on 2025 (MAE -0.00067 and -0.00071, both 95% intervals include 0); repeated once on 2026 ([pre-registered](aging/PREREG_2026.md), [result](aging/RESULTS_2026.md)): vs Marcel **indistinguishable** (-0.00033 [-0.00136, +0.00071]), vs no aging **aging is better** (-0.00126 [-0.00201, -0.00054]); peak age 26-27 ([animated curve](aging/curve.gif); two table medians corrected on 2026-10-08) |
| [development/](development/) | Is each batter ahead of or behind the line the aging model expected for him? | **2026** ([rule](development/RULE_2026.md) merged first, [result](development/RESULTS_2026.md)): 9.7% outside the 90% interval, sd of z 0.996, tails 21 / 19; 2025: z per batter for 2025; out of sample 10.2% outside the 90% interval and sd of z 0.975, but the upper tail is heavier (6.8% vs 3.4%) |

The two animated figures are shown with Japanese captions in 「ひと目でわかる」 above
([aging/curve.gif](aging/curve.gif), [development/out/tracker_2025.gif](development/out/tracker_2025.gif)).

The aging test is pre-registered: the question, data, metric and the readings of
each possible outcome were committed before the first fit, and results are
reported as they come out. The 2025 development tracker is not: its pass rule was
written before the first run but arrived in the same commit as the script and
its output (see development/README.md).
