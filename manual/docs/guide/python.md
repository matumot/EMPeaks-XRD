---
title: "Python から XRD の結晶化度を求める"
description: "EMPeaks.XRD の Python API の使い方。XRD プロファイルの読みこみ、ピークフィット、結晶化度の計算、多数のプロファイルの一括処理をコードの例で説明します。"
---

# 10. Python から使う

コマンドでできることは、すべて Python からもできます。Jupyter で図を見ながら進めるときに便利です。

## 1 本をフィットする

```python
from EMPeaks.XRD import XRDPeakModel, read_profile, load_peaks

x, y = read_profile("data/profile_0001.txt")
model = XRDPeakModel(load_peaks("peaks.csv"), x_min=4.0, x_max=26.0)
res = model.fit(x, y)

print(res.crystallinity, res.chi2_reduced)
model.plot(x, y)
```

## ピークをコードで決める

```python
from EMPeaks.XRD import PeakSpec, XRDPeakModel

peaks = [
    PeakSpec(center=7.55, fwhm=0.3, name="c110"),                       # 位置 ±0.2、幅 0.1〜1.5、η 0〜1
    PeakSpec(center=9.04, fwhm=0.3, name="c040", eta_range=(0.0, 0.5)),  # η を 0.5 までに
    PeakSpec(center=8.7, fwhm=3.3, kind="amorphous", name="am1",
             center_range=(7.2, 10.2), fwhm_range=(1.5, 12.0)),
]
model = XRDPeakModel(peaks, x_min=4.0, x_max=26.0)
```

## まとめて処理する

```python
from EMPeaks.XRD import read_series, fit_series, write_csv

names, x, Y = read_series("data/lscan_*_2th.txt")   # Y は 1 行 1 プロファイル

def show(i, n, r):
    if i % 100 == 0:
        print(i, names[i], round(r.crystallinity, 4))

ref, results = fit_series(x, Y, model, names=names, fix_amorphous_shape=True, progress=show)
write_csv(results, "results.csv", names)
```

## おもなクラスと関数

| 名前 | 役目 |
|---|---|
| `PeakSpec(center, fwhm, kind, name, center_range, fwhm_range, eta, eta_range)` | 1 本のピークと拘束 |
| `XRDPeakModel(peaks, x_min, x_max, weights="poisson")` | モデル。`fit`、`predict`、`plot`、`crystal_part`、`amorphous_part`、`fix_shapes` |
| `XRDPeakModel.fit(x, y, em_iter=60, lsq=True)` | EM のあと最小二乗。`FitResult` を返す |
| `FitResult` | `crystallinity`、`crystal_sum`、`amorphous_sum`、`chi2_reduced`、`r_wp`、`peaks`（リスト）、`to_row()` |
| `fit_series(x, Y, model, ...)` | まとめて処理。（基準の結果, 結果のリスト）を返す |
| `suggest_peaks(x, y, n=13)` | 結晶性ピークの候補 |
| `read_profile`, `read_series`, `load_peaks`, `save_peaks`, `write_csv` | 読み書き |
| `EMPeaks.XRD.synth` | 合成データ（`pp_profile`、`pp_series`、`pp_peaks`） |
