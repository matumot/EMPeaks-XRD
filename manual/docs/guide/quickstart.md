---
title: "XRD の結晶化度をすぐ試す（合成データ）"
description: "ポリプロピレン（α 型）に似せた合成 XRD プロファイル 50 本を作り、まとめてピークフィットして結晶化度を求め、正解と比べるまでのチュートリアルです。"
---

# 6. すぐ試す（合成データ）

自分のデータを使う前に、付属の **合成データ** で一通り動かしてみます。ポリプロピレン（α 型）に似せたプロファイルを 50 本作り、まとめてフィットして、正解の結晶化度と比べます。

## 1. 合成データを作る

作業フォルダで実行します。

```powershell
empeaks xrd example xrd-example
```

次のものができます。

| ファイル | 中身 |
|---|---|
| `xrd-example/profiles/synth_0001.txt` … `synth_0050.txt` | プロファイル（2θ と強度の 2 列、15 keV、0.08° 刻み） |
| `xrd-example/peaks.csv` | ピーク表（結晶性 13 本、非晶性 2 本） |
| `xrd-example/truth.csv` | 正解の結晶化度 |

## 2. 1 本をフィットする

```powershell
empeaks xrd fit xrd-example/profiles/synth_0001.txt --peaks xrd-example/peaks.csv --plot fit_0001.png
```

結晶化度、フィットの良さ、各ピークの位置・幅・η・面積が表示され、図が `fit_0001.png` に保存されます。

```text
crystallinity = 0.4367   chi2_red = 0.103   Rwp = 0.0493   0.68 s
    c110 crystal   center    7.553  fwhm  0.296  eta  0.36  area     91.283
    c040 crystal   center    9.039  fwhm  0.306  eta  0.28  area     65.727
    ...
```

このプロファイルの正解は 0.450 です（`xrd-example/truth.csv`）。数値は乱数や PC によって少し変わります。

## 3. 50 本をまとめてフィットする

```powershell
empeaks xrd series "xrd-example/profiles/*.txt" --peaks xrd-example/peaks.csv -o results.csv --plot crystallinity.png --fix-amorphous-shape
```

`results.csv` に 1 行 1 プロファイルで結果が書き出され、`crystallinity.png` に結晶化度の並びが描かれます。

![合成データの結晶化度](/img/series.png)

*黒線が正解。● は非晶性ピークの形も毎回フィットしたもの、□ は平均プロファイルで決めた形に固定したもの（`--fix-amorphous-shape`）。*

## 4. Python から（同じことを）

```python
from EMPeaks.XRD import XRDPeakModel, read_series, load_peaks, fit_series, write_csv

names, x, Y = read_series("xrd-example/profiles/*.txt")
model = XRDPeakModel(load_peaks("xrd-example/peaks.csv"), x_min=4.0, x_max=26.0)
ref, results = fit_series(x, Y, model, names=names, fix_amorphous_shape=True)
write_csv(results, "results.csv", names)
print([round(r.crystallinity, 3) for r in results[:5]])
```

## 次に読むところ

自分のデータでは、まず [7. ピーク表を作る](./peak-table) から始めます。
