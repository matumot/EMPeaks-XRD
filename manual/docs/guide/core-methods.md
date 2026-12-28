---
title: "ピークフィットの方法を選ぶ：EM、決定論的アニーリング、最小二乗"
description: "EMPeaks のフィット方法の選び方。スペクトル適応 EM アルゴリズム、乱数の初期値による試行、ピークの数を自動で選ぶ決定論的アニーリング、最小二乗による仕上げを説明します。"
---

# 4. フィットの方法を選ぶ

`fit(x, y, method=...)` の `method` で、フィットの方法を選びます。

| `method` | 何をするか | 使いどころ |
|---|---|---|
| `"adapted_em"`（既定） | スペクトル適応 EM | ふつうはこれ |
| `"smart"` | ① 乱数の初期値で `trial` 回の EM → ② いちばん良いものから EM → ③ 最小二乗で仕上げ | 1 本をていねいに合わせたいとき |
| `"deterministic_annealing"` | ディリクレ事前分布つきの決定論的アニーリング。いらないピークの混合比を 0 にする | ピークの数が分からないとき |
| `"leastsq"` | 最小二乗 | EM の結果を仕上げるとき |
| `"l2div"` | L2 ダイバージェンスの最小化 | |

## スペクトル適応 EM の流れ

1. **E ステップ**：各点の強度を、いまの成分（ピークと背景）の値の比で分けます。
2. **M ステップ**：成分ごとに、自分に割り振られた強度だけを見て、形と混合比を更新します。
3. 対数尤度の変化が `r_eps` より小さくなるまでくりかえします（最大 `max_iter` 回）。

成分ごとの小さな問題に分かれるので、すべてのパラメータをいっしょに動かす最小二乗よりも、初期値に強く、速く動きます。

## 乱数の初期値で何回か試す（sampling）

```python
info = gmm.sampling(x, y, trial=20)
```

初期値を乱数で `trial` 回変えて EM を行い、尤度（`criteria="likelihood"`）がいちばん高いものを残します。Rust の計算部分が入っていると、試行は並列に走ります。

## ピークの数を自動で選ぶ（決定論的アニーリング）

ピークの数 `K` を多めにとり、ディリクレ事前分布で、いらないピークの混合比を 0 に追いこみます。

```python
gmm = GaussianMixture.GaussianMixtureModel(K=10, background="linear")
gmm.Dirichlet_alpha = 0.5      # 1 より小さくすると、まばらにする力がはたらく
gmm.deterministic_annealing(x, y)
```

くわしくは Matsumura et al., STAM Methods 4, 2373046 (2024) を見てください。

## 計算の中心（Rust と Python）

v3.0 から、EM の計算は Rust（`empeaks_rust_core`）で行います。ホイールで入れれば自動で使われます。Python で書かれた元の計算を使いたいときは、環境変数で切り替えます。

```powershell
$env:EMPEAKS_BACKEND = "python"
```

`auto`（既定）は、Rust の部分があれば Rust、なければ Python を使います。

::: info XRD 拡張の計算
XRD 拡張（`EMPeaks.XRD`）は、いまは Python（numpy と scipy）だけで計算しています。`EMPEAKS_BACKEND` の影響は受けません。
:::
