---
title: "ピーク関数と背景のモデル：ガウス、ローレンツ、疑フォークト、フォークト"
description: "EMPeaks で使えるピーク関数（ガウス、ローレンツ、疑フォークト、フォークト、Doniach–Šunjić、TSDC）と、背景のモデル（一様、一次関数、Ramp-Sum、B スプラインなど）の一覧です。"
---

# 3. ピークの形と背景のモデル

## ピークの形

| モジュール | クラス | 形 | 主なパラメータ |
|---|---|---|---|
| `GaussianMixture` | `GaussianMixtureModel` | ガウス | 中心、標準偏差（`sigma_min`〜`sigma_max`） |
| `LorentzianMixture` | `LorentzianMixtureModel` | ローレンツ | 中心、半値半幅（`gamma_min`〜`gamma_max`） |
| `PseudoVoigtMixture` | `PseudoVoigtMixtureModel` | 疑フォークト（ガウスとローレンツの和） | 中心、幅、混合パラメータ |
| `VoigtMixture` | `VoigtMixtureModel` | フォークト（ガウスとローレンツのたたみこみ） | 中心、ガウス幅、ローレンツ幅 |
| `DoniachSunjicMixture` | `DoniachSunjicMixtureModel` | Doniach–Šunjić（金属の XPS の非対称なピーク） | 中心、幅、非対称パラメータ（`alpha_min`〜`alpha_max`） |
| `TSDCMixture` | `TSDCMixtureModel` | 熱刺激脱分極電流（TSDC） | 活性化エネルギー、ピーク温度、緩和時間 |
| `XRD`（このフォーク） | `XRDPeakModel` | 拘束つきの疑フォークト | [7. ピーク表](./peak-table) |

幅の範囲は、モデルを作るときに全ピーク共通で決めます。

```python
from EMPeaks import GaussianMixture
gmm = GaussianMixture.GaussianMixtureModel(K=4, sigma_min=0.2, sigma_max=2.0, background="linear")
```

ピークごとに位置や幅の範囲を決めたいときは、このフォークの [XRD 拡張](./peak-table) を使います（XRD 以外のスペクトルにも使えます）。

## 背景のモデル

`background=` で選びます。背景も混合分布の成分のひとつとして、ピークといっしょに推定されます。

| 指定 | 形 | 使いどころ |
|---|---|---|
| `"none"` | なし | 背景を引いてあるデータ |
| `"uniform"` | 一定 | 平らな背景 |
| `"linear"` | 一次関数（右上がり） | 傾いた背景 |
| `"squareroot"` | $\sqrt{x}$ に比例 | 横軸とともに平方根で増える背景 |
| `"ramp_sum"` | 段差の和（Ramp-Sum） | XPS のピークの両側で高さがちがう背景（Shirley 型の代わり）。段の数は `k_ramp` |
| `"b_spline"` | B スプライン | なめらかに曲がった背景。次数は `degree_spline`、区間の数は `n_section` |

Ramp-Sum の考え方は Matsumura et al., STAM Methods 3, 2159753 (2023) にあります。

```python
gmm = GaussianMixture.GaussianMixtureModel(K=3, background="ramp_sum", k_ramp=5)
```

::: info XRD 拡張の背景
XRD 拡張（`EMPeaks.XRD`）の背景は、範囲の両端の高さを結ぶ直線（両端とも 0 以上）で、右下がりも表せます。非晶性の広いピークと合わせて「非晶性の部分」として数えます。
:::
