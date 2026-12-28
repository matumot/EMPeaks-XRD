---
title: "Spectral peak fitting in Python: EMPeaks basics"
description: "Basics of separating overlapping peaks, as in XPS spectra, with the Python package EMPeaks: a Gaussian mixture fitting example and how to read the results."
---

# 2. Peak separation basics (Python)

This page explains the basics of the EMPeaks core with a synthetic spectrum. It assumes a spectrum with several overlapping peaks, as in XPS.

## The shortest example

```python
import numpy as np
from EMPeaks import GaussianMixture

x = np.loadtxt("spectrum.txt", usecols=0)   # energy
y = np.loadtxt("spectrum.txt", usecols=1)   # intensity (counts)

gmm = GaussianMixture.GaussianMixtureModel(K=3, background="linear")
gmm.sampling(x, y, trial=10)   # try 10 random initial values and keep the best
gmm.fit(x, y)                  # fit again from there
gmm.plot(x, y)                 # plot of the data and the fit
```

- `K`: number of peaks
- `background`: background model ([3. Peak shape and background models](./core-models))
- `sampling`: fits `trial` times with different random initial values and keeps the best result in the model. Use it to avoid local minima.
- `fit`: fits with spectrum-adapted EM, starting from the current parameters (for methods, see [4. Fitting methods](./core-methods)).

![3 Gaussians and a linear background](/img/core_gmm.png)

*Synthetic data (3 Gaussians, a linear background, Poisson noise). The centers 284.6, 286.3, and 288.8 eV are recovered as they are.*

## Getting the results

The fitted values are stored in the object of each peak inside the model.

```python
for k in range(gmm.K):
    peak = gmm.model[k]
    print(f"peak {k}: center {peak.mu:.3f}  sigma {peak.sigma:.3f}  ratio {gmm.pi[k]:.3f}")

print("total counts:", gmm.N_tot)
```

| Value | Meaning |
|---|---|
| `gmm.model[k].mu`, `.sigma` | Center and standard deviation of the Gaussian (for other shapes, `x0`, `gamma`, etc.) |
| `gmm.pi[k]` | Mixing ratio (fraction of the intensity assigned to that peak) |
| `gmm.N_tot` | Total intensity (sum of counts) |
| `gmm.pi[k] * gmm.N_tot` | Intensity of that peak |

The total curve is `gmm.predict(x) * gmm.N_tot`. Each peak is `gmm.pi[k] * gmm.model[k].predict(x) * gmm.N_tot`. The background is stored in `gmm.model[gmm.K:]`.

::: tip Use intensities in counts
Spectrum-adapted EM treats the intensity as a histogram of counts. Set negative values to zero before passing the data. Normalized intensities also work, but values on the scale of counts are more stable.
:::

## All models share the same functions

Models other than Gaussian are used with functions of the same names.

```python
from EMPeaks import LorentzianMixture, PseudoVoigtMixture, VoigtMixture, DoniachSunjicMixture

lmm  = LorentzianMixture.LorentzianMixtureModel(K=2, background="uniform")
pvmm = PseudoVoigtMixture.PseudoVoigtMixtureModel(K=2)
```

| Function | Role |
|---|---|
| `fit(x, y, method="adapted_em", ...)` | Fit |
| `sampling(x, y, trial=10, ...)` | Try several random initial values |
| `deterministic_annealing(x, y)` | Deterministic annealing ([4. Fitting methods](./core-methods)) |
| `predict(x)` | Normalized curve (multiply by `N_tot` for intensity) |
| `plot(x, y)` | Plot |

## Upstream tutorials

Upstream EMPeaks has tutorials (Jupyter notebooks) for v2.0 and v2.1 in `docs/`.

- `docs/EMPeaks_2.0.x_Tutorial.ipynb`
- `docs/EMPeaks_2.1.x_Tutorial.ipynb`

Review articles in Japanese: N. Nagamura et al., Hyomen to Shinku (J. Surf. Sci. Soc. Jpn.) 64(8), 382 (2021) and 67(10), 500 (2024) (in Japanese).
