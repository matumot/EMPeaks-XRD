---
title: "GUI for peak fitting and XRD crystallinity (empeaks deck)"
description: "How to use EMPeaks Deck, a browser-based GUI for spectral peak fitting, including the XRD crystallinity screen."
---

# 5. GUI (empeaks deck)

EMPeaks comes with a browser-based GUI (**EMPeaks Deck**, built with Streamlit). You can load data, choose a model, and fit while viewing the plots.

## Starting

```powershell
empeaks deck
```

Your browser opens `http://localhost:8501`. If it does not open, open this URL yourself. To change the port, use `empeaks deck --port 8502`. To quit, press Ctrl+C in the terminal.

Use "Language" at the top left to switch between English and 日本語.

## Workflow

1. **Data Upload**: Load a CSV or Excel (`.xlsx`) file from the left panel.
2. **Data Dashboard**: Choose the columns for "X Variable" and "Y Variable". Narrow the fitting range with "x Range Slider".
3. **EMPeaks Parameters** (left panel)
   - Select Mixture Model: Gaussian, Lorentzian, pseudo-Voigt, Doniach–Šunjić, Voigt, TSDC
   - K (Component Number) (number of peaks, 1 to 10)
   - Select Background Model: none, uniform, linear, squareroot, ramp_sum, b_spline (for B-spline and Ramp-Sum, their settings also appear)
   - Fitting Method: sampling (several trials from random initial values) or deterministic_annealing (also set Dirichlet Alpha). For TSDC, you can also choose leastsq and others.
   - Input Trial Frequency, Convergence Threshold, Max Iteration
4. Press **Start Optimization**.
5. **Fitting Dashboard**: Use checkboxes to show or hide the total model, each individual peak, and the background. The log-likelihood, RMSE, and processing time are also shown.
6. **Export**: Download the fit result (JSON) and the plot data (CSV).

## The XRD crystallinity screen

Choose **XRD crystallinity** under "Analysis" in the left panel to switch to the XRD screen. It does the same calculation as the `empeaks xrd` command, on screen.

### Left panel

- **Profiles**: load any number of two-column files (2θ and intensity; TXT, DAT, XY or CSV), or one ZIP holding them. They are sorted by file name. Loading stops if a file has different 2θ points.
- **Try with synthetic data (50 profiles)**: try the screen without your own data, on 50 synthetic polypropylene-like profiles.
- **2θ min / max**: the range to fit.
- **Weights**: `poisson` (weight by counting error) or `none`.

### Four tabs

1. **Data**: a map of the intensity of all profiles, and the mean profile. The blue band is the range to fit.
2. **Peak table**: build the peak table ([7. Making a peak table](./peak-table)) on screen.
   - "Suggest crystalline peaks from the mean profile" proposes crystalline peaks (amorphous rows are kept).
   - "Add one amorphous peak" adds one broad peak.
   - Edit the table directly. `kind` is `crystal` or `amorphous`. Setting min and max to the same value fixes the parameter.
   - Load and download the table as CSV, in the same format as the command line.
3. **Fit one profile**: fit the mean profile or one chosen profile, and show the crystallinity, Rwp, a plot of each component and the fitted peaks. Use this to check the peak table.
4. **Fit all**: fit all profiles in order, the same way as [9. Fitting many profiles at once](./series).
   - Options: fix the amorphous shape to the mean-profile fit, guard against local minima, skip weak profiles, fit only the first N.
   - A progress bar runs; at the end you get a crystallinity plot, the largest step between neighbours and a results table.
   - Download the results as CSV, and pick one profile to see its fit.

::: tip Many profiles
Fitting on screen is a little slower than the command. For more than a few hundred profiles, settle the peak table on screen, save it as CSV, and run the batch with `empeaks xrd series`.
:::
