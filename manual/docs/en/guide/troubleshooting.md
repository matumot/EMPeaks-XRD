---
title: "Troubleshooting installation and fitting"
description: "Solutions for common EMPeaks-XRD problems: command not found, conflict with upstream, peaks left in the residual, parameters stuck at their bounds, and jumps in crystallinity."
---

# 13. Troubleshooting

## `empeaks` is not found

You are not in the virtual environment, or it was installed in a different environment. Try `uv run empeaks --help` in the working folder. If it works, either prefix commands with `uv run` or activate the virtual environment first ([1. Setup](./setup)).

## Conflict with upstream EMPeaks

Upstream `empeaks` and this fork's `empeaks-xrd` are both imported under the name `EMPeaks`. If both are installed in the same environment, the one installed later overwrites the other. Removing one also breaks the other.

```powershell
uv pip list
```

If both `empeaks` and `empeaks-xrd` appear, recreate the environment.

```powershell
Remove-Item -Recurse -Force .venv
```

```powershell
uv venv --python 3.12
```

Then reinstall by following [1. Setup](./setup).

## `2θ grid differs` appears

Some of the files read by `empeaks xrd series` have a different 2θ step or number of points. Put files from each measurement condition in separate folders and process them separately.

## A bump remains in the residual

A peak is missing there. Add a row to the peak table. Start with the position at the top of the residual bump and the width at about the half width of that bump.

## Parameters stick to the range limits

- Position sticks to a limit: The initial value is off from the actual position. Check the plot and correct `center`.
- Width sticks to the upper limit (such as 1.5°): The peak is actually two overlapping peaks, or it is picking up an amorphous hump.
- η sticks to 0 or 1: This is usually fine (an almost Gaussian or almost Lorentzian shape).

## Crystallinity jumps between neighboring profiles

- Compare with `--fix-amorphous-shape` ([9. Fitting many profiles at once](./series#should-the-amorphous-shape-be-fixed)).
- If you use `--no-guard`, remove it.
- Plot the jumping profiles one by one with `empeaks xrd fit`, and see which component's share has changed.

## Some profiles are very slow

Profiles with almost no intensity (positions off the sample, times when the shutter was closed, etc.) take a long time, because the fit searches for peaks that cannot be found. They are skipped with `--min-total` (default 0.3). If too many are skipped, lower the value. If too few are skipped, raise it.

## Some points have zero intensity

Exclude points with zero intensity (for example, at the edge of the detector) from the range with `--x-min` / `--x-max`. A run of zeros inside the range makes the weighted fit unstable.

## Loading data is slow

Data in a cloud folder such as Google Drive can be slow to read file by file (in one case, 2000 files took tens of minutes). Copy the ZIP to a local disk and extract it there. Then the files load in a few seconds.
