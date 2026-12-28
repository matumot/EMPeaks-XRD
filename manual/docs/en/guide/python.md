---
title: "Calculating XRD crystallinity from Python"
description: "How to use the EMPeaks.XRD Python API: read XRD profiles, fit peaks, calculate crystallinity, and process many profiles, with code examples."
---

# 10. Using it from Python

Everything the command can do is also available from Python. This is useful in Jupyter, where you can check plots as you go.

## Fit one profile

```python
from EMPeaks.XRD import XRDPeakModel, read_profile, load_peaks

x, y = read_profile("data/profile_0001.txt")
model = XRDPeakModel(load_peaks("peaks.csv"), x_min=4.0, x_max=26.0)
res = model.fit(x, y)

print(res.crystallinity, res.chi2_reduced)
model.plot(x, y)
```

## Define peaks in code

```python
from EMPeaks.XRD import PeakSpec, XRDPeakModel

peaks = [
    PeakSpec(center=7.55, fwhm=0.3, name="c110"),                       # position ±0.2, width 0.1–1.5, η 0–1
    PeakSpec(center=9.04, fwhm=0.3, name="c040", eta_range=(0.0, 0.5)),  # η up to 0.5
    PeakSpec(center=8.7, fwhm=3.3, kind="amorphous", name="am1",
             center_range=(7.2, 10.2), fwhm_range=(1.5, 12.0)),
]
model = XRDPeakModel(peaks, x_min=4.0, x_max=26.0)
```

## Process many profiles

```python
from EMPeaks.XRD import read_series, fit_series, write_csv

names, x, Y = read_series("data/lscan_*_2th.txt")   # Y has one profile per row

def show(i, n, r):
    if i % 100 == 0:
        print(i, names[i], round(r.crystallinity, 4))

ref, results = fit_series(x, Y, model, names=names, fix_amorphous_shape=True, progress=show)
write_csv(results, "results.csv", names)
```

## Main classes and functions

| Name | Role |
|---|---|
| `PeakSpec(center, fwhm, kind, name, center_range, fwhm_range, eta, eta_range)` | One peak and its constraints |
| `XRDPeakModel(peaks, x_min, x_max, weights="poisson")` | The model. `fit`, `predict`, `plot`, `crystal_part`, `amorphous_part`, `fix_shapes` |
| `XRDPeakModel.fit(x, y, em_iter=60, lsq=True)` | EM, then least squares. Returns a `FitResult` |
| `FitResult` | `crystallinity`, `crystal_sum`, `amorphous_sum`, `chi2_reduced`, `r_wp`, `peaks` (list), `to_row()` |
| `fit_series(x, Y, model, ...)` | Process many profiles. Returns (reference result, list of results) |
| `suggest_peaks(x, y, n=13)` | Candidate crystalline peaks |
| `read_profile`, `read_series`, `load_peaks`, `save_peaks`, `write_csv` | Reading and writing |
| `EMPeaks.XRD.synth` | Synthetic data (`pp_profile`, `pp_series`, `pp_peaks`) |
