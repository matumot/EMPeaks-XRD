---
title: "Peak and background models: Gaussian, Lorentzian, pseudo-Voigt, Voigt"
description: "Peak shapes in EMPeaks (Gaussian, Lorentzian, pseudo-Voigt, Voigt, Doniach–Šunjić, TSDC) and background models (uniform, linear, Ramp-Sum, B-spline, and others)."
---

# 3. Peak shape and background models

## Peak shapes

| Module | Class | Shape | Main parameters |
|---|---|---|---|
| `GaussianMixture` | `GaussianMixtureModel` | Gaussian | Center, standard deviation (`sigma_min`–`sigma_max`) |
| `LorentzianMixture` | `LorentzianMixtureModel` | Lorentzian | Center, half width at half maximum (`gamma_min`–`gamma_max`) |
| `PseudoVoigtMixture` | `PseudoVoigtMixtureModel` | Pseudo-Voigt (sum of Gaussian and Lorentzian) | Center, width, mixing parameter |
| `VoigtMixture` | `VoigtMixtureModel` | Voigt (convolution of Gaussian and Lorentzian) | Center, Gaussian width, Lorentzian width |
| `DoniachSunjicMixture` | `DoniachSunjicMixtureModel` | Doniach–Šunjić (asymmetric peaks in XPS of metals) | Center, width, asymmetry parameter (`alpha_min`–`alpha_max`) |
| `TSDCMixture` | `TSDCMixtureModel` | Thermally stimulated depolarization current (TSDC) | Activation energy, peak temperature, relaxation time |
| `XRD` (this fork) | `XRDPeakModel` | Constrained pseudo-Voigt | [7. Peak table](./peak-table) |

The width range is set once for all peaks when you create the model.

```python
from EMPeaks import GaussianMixture
gmm = GaussianMixture.GaussianMixtureModel(K=4, sigma_min=0.2, sigma_max=2.0, background="linear")
```

To set position and width ranges for each peak, use this fork's [XRD extension](./peak-table). It also works for spectra other than XRD.

## Background models

Choose with `background=`. The background is one component of the mixture distribution and is estimated together with the peaks.

| Setting | Shape | When to use |
|---|---|---|
| `"none"` | None | Data with the background already subtracted |
| `"uniform"` | Constant | Flat background |
| `"linear"` | Linear function (increasing) | Sloped background |
| `"squareroot"` | Proportional to $\sqrt{x}$ | Background that grows as the square root of the horizontal axis |
| `"ramp_sum"` | Sum of steps (Ramp-Sum) | XPS background with different heights on the two sides of a peak (an alternative to the Shirley type). The number of steps is `k_ramp` |
| `"b_spline"` | B-spline | Smoothly curved background. The degree is `degree_spline` and the number of sections is `n_section` |

The idea of Ramp-Sum is described in Matsumura et al., STAM Methods 3, 2159753 (2023).

```python
gmm = GaussianMixture.GaussianMixtureModel(K=3, background="ramp_sum", k_ramp=5)
```

::: info Background in the XRD extension
The background in the XRD extension (`EMPeaks.XRD`) is a straight line connecting the heights at the two ends of the range (both ends 0 or higher). It can also slope downward. It is counted together with the broad amorphous peaks as "the amorphous part".
:::
