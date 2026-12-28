---
title: "What is EMPeaks-XRD? XRD crystallinity in Python"
description: "EMPeaks-XRD is an unofficial fork of EMPeaks, the spectrum-adapted EM peak fitting package, with an extension that calculates crystallinity from XRD (X-ray diffraction) profiles. Features and differences from upstream."
---

# What is EMPeaks-XRD?

**EMPeaks-XRD** is an **unofficial fork** of the peak separation package [EMPeaks](https://github.com/yasunobu-ando/EMPeaks). It adds an extension (`EMPeaks.XRD`) that finds the **crystallinity** from XRD profiles.

- The distribution name is `empeaks-xrd`, which keeps it separate from upstream EMPeaks (`empeaks`).
- Versions look like `3.0.0+xrd.1`. The part before `+` is the upstream version it is based on.
- The Python import name is `EMPeaks`, the same as upstream. All upstream features (GMM and others, the GUI) are included as they are.
- For this reason, **you cannot install it together with upstream `empeaks`**. It replaces upstream EMPeaks ([1. Setup](./setup)).

## What is EMPeaks?

EMPeaks is a Python package for spectral peak separation using the **spectrum-adapted EM algorithm**. It was developed by Matsumura, Ando, and colleagues at AIST. Ando now continues its development at Science Tokyo.

- It treats the intensity as "the number of counts that fell at each energy" and estimates it as a mixture distribution of peaks by maximum likelihood.
- It is more robust to initial values than least squares. It processes many spectra quickly (e.g., maps from scanning micro-XPS).
- Since v3.0, the computational core is written in Rust, and a GUI (`empeaks deck`) is included.

![Example of the EMPeaks Gaussian mixture model](/img/core_gmm.png)

*A synthetic XPS-like spectrum separated into 3 Gaussians and a linear background ([2. Peak separation basics](./core-basics)).*

## What the XRD extension adds

![Example fit with the XRD extension](/img/fit_one.png)

*Fit of a synthetic polypropylene-like XRD profile. Red: total. Blue: crystalline peaks. Orange: amorphous peaks and background.*

| | Pseudo-Voigt in EMPeaks core (`PseudoVoigtMixture`) | XRD extension (`EMPeaks.XRD`) |
|---|---|---|
| Constraints | One width range shared by all peaks | Position, width, and η ranges for each peak |
| η (Lorentzian fraction) | Searched within 0.8–1.0 | 0–1 (range can be set) |
| Initial values | Random (several trials; the best is kept) | Given by a peak table (candidates can be listed automatically) |
| Computation | Spectrum-adapted EM | Spectrum-adapted EM, then refined by bounded least squares |
| Batch processing | — | Continues each fit from the previous result, watches for local minima, skips low-intensity profiles |
| Crystallinity | — | Yes |
| Command | `empeaks deck` (GUI) | `empeaks xrd ...`, XRD screen in the GUI |

## Background of this project

When the crystallinity of a polymer is needed from thousands of XRD profiles (for example a depth scan), least-squares fitting with bounds on each peak is slow per profile, and neighboring, nearly identical profiles can give jumping crystallinity values (local minima). We therefore kept the ideas of EMPeaks and made it possible to apply the constraints commonly used in such analyses: crystalline and amorphous peaks, a linear background, and per-peak bounds on position, width and η.

All figures and examples in this manual use **synthetic data**. No measured data are included.

## What to read next

- Install first: [1. Setup](./setup)
- Using the core: [2. Peak separation basics](./core-basics), [5. GUI](./gui)
- XRD: [6. Quick start](./quickstart) → [7. Making a peak table](./peak-table) → [9. Batch processing](./series)
