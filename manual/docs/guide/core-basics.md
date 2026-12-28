---
title: "Python でスペクトルのピーク分離：EMPeaks の基本"
description: "Python パッケージ EMPeaks で、XPS のようにピークが重なったスペクトルをピーク分離する基本。混合ガウスモデルによるフィットの例と、結果の取り出し方を説明します。"
---

# 2. ピーク分離の基本（Python）

ここでは、EMPeaks 本体の使い方の基本を、合成したスペクトルで説明します。XPS のように、いくつかのピークが重なったスペクトルを想定しています。

## いちばん短い例

```python
import numpy as np
from EMPeaks import GaussianMixture

x = np.loadtxt("spectrum.txt", usecols=0)   # エネルギー
y = np.loadtxt("spectrum.txt", usecols=1)   # 強度（カウント）

gmm = GaussianMixture.GaussianMixtureModel(K=3, background="linear")
gmm.sampling(x, y, trial=10)   # 乱数の初期値で 10 回試し、いちばん良いものを残す
gmm.fit(x, y)                  # そこから、もう一度フィット
gmm.plot(x, y)                 # データとフィット結果の図
```

- `K`：ピークの数
- `background`：背景のモデル（[3. ピークの形と背景のモデル](./core-models)）
- `sampling`：初期値を乱数で `trial` 回変えてフィットし、いちばん良い結果をモデルに残します。局所解を避けるために使います。
- `fit`：いまのパラメータから、スペクトル適応 EM でフィットします（方法は [4. フィットの方法](./core-methods)）。

![ガウス 3 本と一次関数の背景](/img/core_gmm.png)

*合成データ（3 本のガウスと一次関数の背景、ポアソン雑音）。中心 284.6、286.3、288.8 eV がそのまま求まっています。*

## 結果を取り出す

フィットした値は、モデルの中の各ピークのオブジェクトに入っています。

```python
for k in range(gmm.K):
    peak = gmm.model[k]
    print(f"peak {k}: center {peak.mu:.3f}  sigma {peak.sigma:.3f}  ratio {gmm.pi[k]:.3f}")

print("total counts:", gmm.N_tot)
```

| 値 | 意味 |
|---|---|
| `gmm.model[k].mu`、`.sigma` | ガウスの中心と標準偏差（ほかの形では `x0`、`gamma` など） |
| `gmm.pi[k]` | 混合比（そのピークに割り振られた強度の割合） |
| `gmm.N_tot` | 全体の強度（カウントの合計） |
| `gmm.pi[k] * gmm.N_tot` | そのピークの強度 |

曲線の値は `gmm.predict(x) * gmm.N_tot` で、1 本ずつは `gmm.pi[k] * gmm.model[k].predict(x) * gmm.N_tot` で計算できます。背景は `gmm.model[gmm.K:]` に入っています。

::: tip 強度はカウントで
スペクトル適応 EM は、強度をカウントのヒストグラムとみなします。負の値はゼロにしてから渡してください。規格化した強度でも動きますが、カウントに近い大きさのほうが安定します。
:::

## 関数のつくりかたはどのモデルも同じ

ガウス以外のモデルも、同じ名前の関数で使えます。

```python
from EMPeaks import LorentzianMixture, PseudoVoigtMixture, VoigtMixture, DoniachSunjicMixture

lmm  = LorentzianMixture.LorentzianMixtureModel(K=2, background="uniform")
pvmm = PseudoVoigtMixture.PseudoVoigtMixtureModel(K=2)
```

| 関数 | 役目 |
|---|---|
| `fit(x, y, method="adapted_em", ...)` | フィット |
| `sampling(x, y, trial=10, ...)` | 乱数の初期値で何回か試す |
| `deterministic_annealing(x, y)` | 決定論的アニーリング（[4. フィットの方法](./core-methods)） |
| `predict(x)` | 規格化した曲線（`N_tot` を掛けると強度） |
| `plot(x, y)` | 図 |

## 本家のチュートリアル

本家には、v2.0 と v2.1 のチュートリアル（Jupyter ノートブック）が `docs/` にあります。

- `docs/EMPeaks_2.0.x_Tutorial.ipynb`
- `docs/EMPeaks_2.1.x_Tutorial.ipynb`

日本語の解説記事として、永村直佳 ほか, 表面と真空 64(8), 382 (2021) と 67(10), 500 (2024) があります。
