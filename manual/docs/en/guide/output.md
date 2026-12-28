---
title: "Reading the crystallinity output (CSV columns)"
description: "Meaning of the CSV columns written by empeaks xrd series: crystallinity, crystalline and amorphous sums, reduced chi-square, and points to note."
---

# 12. Reading the output (CSV columns)

In the CSV from `empeaks xrd series`, each row is one profile.

| Column | Meaning |
|---|---|
| `index` | Order, counted from 0 |
| `name` | File name (without extension) |
| `crystallinity` | Crystallinity ([11. How it works](./how-it-works#crystallinity)) |
| `crystal_sum` | Sum of the crystalline curve values inside the fit range |
| `amorphous_sum` | Likewise, sum of the amorphous peaks and the linear function |
| `chi2_reduced` | Reduced χ² (weighted sum of squared residuals ÷ degrees of freedom) |
| `r_wp` | Weighted R factor |
| `success` | Whether the least squares converged |
| `seconds` | Time spent on this profile |
| `bg_left`, `bg_right` | Heights of the linear function at the left and right ends of the range |
| `<name>_area` | Peak area (the total area, including tails outside the range) |
| `<name>_center` | Position (degrees) |
| `<name>_fwhm` | Full width at half maximum (degrees) |
| `<name>_eta` | Lorentzian fraction |

`<name>` is the `name` in the peak table.

## Notes

- `crystal_sum + amorphous_sum` is the total intensity of that profile (sum of the fitted curve). Use it to follow how intensity changes with position.
- The absolute size of `chi2_reduced` depends on the intensity unit of the data (counts or normalized values). Use it only to compare profiles. A profile where it suddenly becomes large is a candidate to check in a plot.
- A peak whose values sit at the range limits (for example, `_center` at exactly the initial value ±0.2, or `_fwhm` at exactly 1.5) over many profiles is a candidate for revising the peak table.
