# baseball-bayes

## ひと目でわかる

**何を調べた？** 打者は何歳ごろに一番よく打ち、そのあとどれくらい落ちていくのか（**年齢カーブ**）。そして、その年齢カーブを使うと「来年の打撃成績」の予測は、昔からある簡単な予測法（**Marcel**：過去 3 年の成績を重み付きで平均し、リーグ平均に少し寄せ、年齢で少し補正する方法）より当たるのか。

打撃成績の物差しは **wOBA**（出塁・長打をまとめて 1 つの数字にした打撃の総合指標）。下の図では「1 ポイント＝ wOBA .001」で表しています。

**わかったこと**
- MLB の打者は **26〜27 歳がピーク**。36 歳では約 40 ポイント、40 歳では約 73 ポイント下がります（2015〜2024 年の打者から推定）。
- 2025 年の成績を予測したテストでは、年齢カーブのモデルの外れ方は Marcel よりわずかに小さかったものの、その差は 1 シーズン（410 人）のデータで見分けられる大きさではなく、前もって決めたルールどおり **「区別できない」** と判定しました（「差がない」と言い切るものではありません）。

![MLB の打者の年齢カーブを 20 歳から 40 歳まで 1 歳ずつ描くアニメーション](aging/curve.gif)

*年齢カーブ：線はいちばんありそうな値、帯は 90% の幅。ピーク（26〜27 歳）を 0 として、各年齢でどれだけ下がるかを表します。*

![2025 年の予測テストの結果：3 つの方法の平均誤差と、その差の 95% 区間](docs/images/result_2025.png)

*2025 年の予測テスト。左：3 つの方法の平均の外れ方（小さいほど良い）。右：年齢カーブありとの差。横線（95% 区間）が 0 をまたいでいるので、どちらも「区別できない」。図は [`docs/make_readme_figs.py`](docs/make_readme_figs.py) がテスト本番の出力 [`results.json`](aging/runs/final-20260926T081005Z/results.json) から描いています。*

![4 人の若手打者について、モデルが 2024 年までに引いた線と 2025 年の実際](development/out/tracker_2025.gif)

*おまけ（事前登録はしていない分析）：25 歳以下の 4 人について、モデルが 2024 年まで引いてきた「この選手ならこのくらい」という線と、2025 年の実際。縦の棒は 90% の予測幅。Perdomo と Turang は棒より上（予想以上）、Harris II と Peraza は棒より下（予想以下）でした。*

**流れ**

```mermaid
flowchart TD
    A["📦 打者ごとの年度別成績<br/>（mlb-data-pipeline が公開している<br/>Hugging Face のデータ）"] --> B["🧮 Stan で年齢カーブを推定<br/>（GitHub Actions で実行）"]
    B --> C["🔮 2025 年の wOBA を予測<br/>（2024 年までのデータだけ使用）"]
    C --> D["⚖️ 実際の 2025 年と比べて<br/>Marcel・年齢カーブなしと勝負"]
    D --> E["📝 事前に決めたルールで判定<br/>（良い／悪い／区別できない）"]
```

テストの問い・データ・物差し・判定ルールは、最初の本番の計算より前に [aging/PREREG.md](aging/PREREG.md) として公開（事前登録）しています。結果の詳細は [aging/RESULTS.md](aging/RESULTS.md)。

---

Bayesian models for baseball data, written in Stan and run on GitHub Actions
(free for public repositories). Inputs are the analysis marts published by
[mlb-data-pipeline](https://github.com/yasumorishima/mlb-data-pipeline) to
[yasumorishima/mlb-stats](https://huggingface.co/datasets/yasumorishima/mlb-stats/tree/main/marts).

| Model | What it asks | Status |
| --- | --- | --- |
| [aging/](aging/) | Does a dynamic hierarchical aging curve project next-season wOBA better than Marcel? | [pre-registered](aging/PREREG.md), [result](aging/RESULTS.md): vs Marcel and vs no aging both **indistinguishable** on 2025 (MAE -0.00067 and -0.00071, both 95% intervals include 0); peak age 26-27 ([animated curve](aging/curve.gif); two table medians corrected on 2026-10-08) |
| [development/](development/) | Is each batter ahead of or behind the line the aging model expected for him? | z per batter for 2025; out of sample 10.2% outside the 90% interval and sd of z 0.975, but the upper tail is heavier (6.8% vs 3.4%) |

The two animated figures are shown with Japanese captions in 「ひと目でわかる」 above
([aging/curve.gif](aging/curve.gif), [development/out/tracker_2025.gif](development/out/tracker_2025.gif)).

The aging test is pre-registered: the question, data, metric and the readings of
each possible outcome were committed before the first fit, and results are
reported as they come out. The development tracker is not: its pass rule was
written before the first run but arrived in the same commit as the script and
its output (see development/README.md).
