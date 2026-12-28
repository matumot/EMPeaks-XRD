---
title: "Fitting one XRD profile"
description: "How to fit one XRD profile with pseudo-Voigt peaks and get its crystallinity using the empeaks xrd fit command: data format, options, and how to read the plot and results."
---

# 8. Fitting one profile

```powershell
empeaks xrd fit data/profile_0001.txt --peaks peaks.csv --plot fit.png --json fit.json
```

| Option | Meaning | Default |
|---|---|---|
| `--peaks` | Peak table (CSV or JSON) | Required |
| `--x-min`, `--x-max` | 2θ range for the fit | 4, 26 |
| `--weights` | `poisson` (weights from the square root of the intensity) or `none` (no weights) | `poisson` |
| `--em-iter` | Number of initial EM iterations | 80 |
| `--plot` | Save the plot as PNG | — |
| `--json` | Save the result as JSON | — |

## Data format

- Two-column text (2θ, intensity), separated by tabs or spaces.
- Lines starting with `#` are skipped.
- Points outside the range (below `--x-min` or above `--x-max`) are not used. Put points where the intensity is 0 at the detector edges outside the range.

## Reading the plot

![Example fit](/img/fit_one.png)

| Line | Meaning |
|---|---|
| ○ | Data |
| Red | Fitted curve (total) |
| Blue (thick) | Sum of the crystalline peaks |
| Orange (thick) | Sum of the amorphous peaks and the linear function |
| Thin lines | Individual peaks |
| Gray | Residual (data − fit) |

## Results

The screen shows the crystallinity, the reduced χ² (`chi2_red`), the weighted R factor (`Rwp`), the elapsed time, and the values for each peak. The meaning of each item is summarized in [12. Reading the output](./output).
