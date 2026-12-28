---
title: "Quick start: XRD crystallinity with synthetic data"
description: "Tutorial: create 50 synthetic XRD profiles that mimic polypropylene (alpha form), fit them all at once, and compare the crystallinity with the true values."
---

# 6. Quick start (synthetic data)

Before using your own data, run through the whole process with the included **synthetic data**. This creates 50 profiles that mimic polypropylene (alpha form), fits them all at once, and compares the result with the true crystallinity.

## 1. Create the synthetic data

Run this in your working folder.

```powershell
empeaks xrd example xrd-example
```

This creates the following.

| File | Contents |
|---|---|
| `xrd-example/profiles/synth_0001.txt` … `synth_0050.txt` | Profiles (two columns, 2θ and intensity; 15 keV; 0.08° step) |
| `xrd-example/peaks.csv` | Peak table (13 crystalline, 2 amorphous) |
| `xrd-example/truth.csv` | True crystallinity |

## 2. Fit one profile

```powershell
empeaks xrd fit xrd-example/profiles/synth_0001.txt --peaks xrd-example/peaks.csv --plot fit_0001.png
```

The crystallinity, the goodness of fit, and the position, width, η, and area of each peak are shown. The plot is saved to `fit_0001.png`.

```text
crystallinity = 0.4367   chi2_red = 0.103   Rwp = 0.0493   0.68 s
    c110 crystal   center    7.553  fwhm  0.296  eta  0.36  area     91.283
    c040 crystal   center    9.039  fwhm  0.306  eta  0.28  area     65.727
    ...
```

The true value for this profile is 0.450 (`xrd-example/truth.csv`). The numbers vary slightly with the random numbers and the PC.

## 3. Fit all 50 profiles at once

```powershell
empeaks xrd series "xrd-example/profiles/*.txt" --peaks xrd-example/peaks.csv -o results.csv --plot crystallinity.png --fix-amorphous-shape
```

The results are written to `results.csv`, one row per profile. `crystallinity.png` shows the crystallinity of the series.

![Crystallinity of the synthetic data](/img/series.png)

*The black line is the true value. ● : the amorphous peak shapes are also fitted each time. □ : the shapes are fixed to those determined from the mean profile (`--fix-amorphous-shape`).*

## 4. From Python (the same steps)

```python
from EMPeaks.XRD import XRDPeakModel, read_series, load_peaks, fit_series, write_csv

names, x, Y = read_series("xrd-example/profiles/*.txt")
model = XRDPeakModel(load_peaks("xrd-example/peaks.csv"), x_min=4.0, x_max=26.0)
ref, results = fit_series(x, Y, model, names=names, fix_amorphous_shape=True)
write_csv(results, "results.csv", names)
print([round(r.crystallinity, 3) for r in results[:5]])
```

## What to read next

For your own data, start with [7. Making a peak table](./peak-table).
