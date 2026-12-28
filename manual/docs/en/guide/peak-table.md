---
title: "Making an XRD peak table: crystalline and amorphous peaks"
description: "How to write the peak table (CSV) for XRD peak fitting: position and width ranges, crystalline and amorphous peaks, automatic peak suggestions, and how to choose the amorphous peaks."
---

# 7. Making a peak table

In the XRD extension, you give the peaks for the fit as a **peak table** (CSV). Each row is one peak. It holds the initial values and the ranges in which the values may move.

## Peak table columns

| Column | Meaning | If omitted |
|---|---|---|
| `name` | Peak name (becomes a column name in the result CSV) | `p01`, `p02`, … |
| `kind` | `crystal` (crystalline) or `amorphous` (amorphous) | `crystal` |
| `center` | Initial position (2θ, degrees) | Required |
| `center_min`, `center_max` | Position range | `center` ±0.2 |
| `fwhm` | Initial width (full width at half maximum, degrees) | Required |
| `fwhm_min`, `fwhm_max` | Width range | 0.1 to 1.5 |
| `eta` | Initial Lorentzian fraction | 0.5 |
| `eta_min`, `eta_max` | Range of η | 0 to 1 |

If the lower and upper limits of a range are equal, the parameter is **fixed** at that value.

![Pseudo-Voigt function and constraints](/img/pseudo_voigt.png)

*The pseudo-Voigt function mixes a Lorentzian and a Gaussian of the same width in the ratio η : (1 − η). η = 0 is Gaussian; η = 1 is Lorentzian.*

## Example

```csv
name,kind,center,center_min,center_max,fwhm,fwhm_min,fwhm_max,eta,eta_min,eta_max
c110,crystal,7.55,7.35,7.75,0.3,0.1,1.5,0.5,0,1
c040,crystal,9.04,8.84,9.24,0.3,0.1,1.5,0.5,0,1
am1,amorphous,8.67,7.17,10.17,3.3,1.5,12,0.5,0,1
am2,amorphous,21.7,20.2,23.2,6.4,1.5,12,0.5,0,1
```

You can also make it in Excel and save it as CSV (UTF-8).

## Suggesting candidates automatically

Candidate crystalline peaks can be suggested automatically from the profiles. If you give many files, the search uses their **mean**.

```powershell
empeaks xrd suggest "data/*.txt" -n 13 -o peaks.csv
```

- A smoothed 2°-wide moving minimum is subtracted as the background. Then the `-n` peaks that stand out most are chosen.
- The position range is ±0.2°, and the width range is 0.1 to 1.5°.
- **Amorphous peaks are not suggested.** Add their rows yourself, as described below.

## Setting the amorphous peaks

For the amorphous halos (broad humps), look at the whole profile and write their approximate positions and widths.

- Use a wide position range (e.g. ±1.5°) and a wide width range (e.g. 1.5 to 12°).
- A linear background is added automatically and counted as amorphous.
- When you process many profiles, the results are more stable if you determine the amorphous peak shapes from the mean profile and fix them ([9. Batch processing](./series)).

::: tip Example: polypropylene (alpha form)
`EMPeaks.XRD.synth.pp_peaks(energy_kev=15.0)` returns a peak table of PP alpha form with 13 crystalline peaks and 2 amorphous peaks. The 2θ values are literature Cu Kα values converted to the given energy. Use it as a starting point for data measured at other energies.

```python
from EMPeaks.XRD import save_peaks
from EMPeaks.XRD.synth import pp_peaks
save_peaks(pp_peaks(energy_kev=15.0), "peaks_pp_15keV.csv")
```
:::

## Checking the table

When the peak table is ready, [8. fit one profile](./fit-one) (the mean profile or a representative one). Look at the plot and check the following.

- Are there large peaks or dips left in the residual (gray line)? If so, add a peak there.
- Are any parameters stuck at the edge of their range (for example, a position shifted by exactly ±0.2°, or a width of exactly 1.5°)? If so, revise the initial value or the range.
