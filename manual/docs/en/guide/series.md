---
title: "Batch crystallinity from many XRD profiles"
description: "How to fit many XRD profiles at once, such as depth scans and time series, and get the crystallinity of each with the empeaks xrd series command."
---

# 9. Fitting many profiles at once

Fit many similar profiles in one run, such as a depth scan or a time series.

```powershell
empeaks xrd series "data/lscan_*_2th.txt" --peaks peaks.csv -o results.csv --plot crystallinity.png --fix-amorphous-shape
```

- Files are processed **in name order**. Pad the numbers with zeros (`0001`, `0002`, …).
- All files must have the same 2θ step.

| Option | Meaning | Default |
|---|---|---|
| `--peaks` | Peak table | Required |
| `-o` | Result CSV | `results.csv` |
| `--plot` | Save the crystallinity sequence as a PNG | — |
| `--fix-amorphous-shape` | Fix the position, width, and η of the amorphous peaks to the values from the mean profile (the area is fitted each time) | Not fixed |
| `--no-guard` | Skip the "guard" described below (faster) | Guard on |
| `--limit N` | Process only the first N profiles (for testing) | All |
| `--min-total F` | Skip profiles whose total intensity in the range is less than F times the median over all profiles | 0.3 |
| `--x-min`, `--x-max`, `--weights` | Same as [8. Fitting one profile](./fit-one) | |

## Processing steps

0. Find profiles with almost no intensity (for example, positions off the sample) and **skip** them (`--min-total`). They stay in the CSV, with `success` set to `False` and empty values (NaN). For such profiles, the fit searches for peaks that do not exist. This takes a very long time and gives no meaningful answer.
1. Fit the **mean profile** of the remaining profiles (EM, then least squares). Use this as the **reference**.
2. The first profile starts from the reference, with the areas scaled to match the total intensity.
3. From the second profile on, each fit starts from **the previous result** (neighbors are very similar, so this is fast and stable).
4. **Guard**: Fit the same profile again, starting from the reference. If that result is better, use it instead. This stops one local minimum from propagating to later profiles.

## Should the amorphous shape be fixed?

The tails of crystalline peaks and a broad amorphous peak can sometimes explain the data equally well. Then neighboring, very similar profiles can give very different crystallinity values.

With `--fix-amorphous-shape`, the shape of the amorphous peaks (position, width, η) is fixed to the values from the mean profile. **Only the area** is fitted for each profile.

- The scatter in crystallinity becomes smaller, and the calculation is faster (fewer free parameters).
- On the other hand, if the shape of the amorphous part itself changes with position in the sample, this change is not captured.

We recommend processing the data both ways and checking that the conclusion does not change.

![Comparison with and without fixing](/img/series.png)

## Time estimate

313 points (0.08° step), 13 crystalline and 2 amorphous peaks, on an ordinary laptop:

| Setting | Per profile |
|---|---|
| Amorphous shape fixed (`--fix-amorphous-shape`) | About 0.5 s |
| Not fixed | About 1.4 s |
| With `--no-guard` | About half of the above |

1000 profiles take about 10 minutes with the shape fixed.

## Try a few first

```powershell
empeaks xrd series "data/*.txt" --peaks peaks.csv -o test.csv --limit 50
```
