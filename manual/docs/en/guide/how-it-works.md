---
title: "How XRD crystallinity is calculated: pseudo-Voigt fitting and EM"
description: "The method behind EMPeaks-XRD: a model of pseudo-Voigt peaks and a linear background, a two-stage fit with spectrum-adapted EM and bounded least squares, and the definition of crystallinity."
---

# 11. How it works

## Model

The intensity $y(x)$ in the fit range $[x_\mathrm{min}, x_\mathrm{max}]$ is modeled as the following sum.

$$
\hat y(x) = \sum_{k} A_k\, \mathrm{PV}(x; c_k, w_k, \eta_k) + b(x)
$$

- $\mathrm{PV}$: pseudo-Voigt function with unit area (same form as Origin's `PsdVoigt1`)

$$
\mathrm{PV}(x; c, w, \eta) = \eta\, \frac{2}{\pi w}\,\frac{1}{1 + 4(x-c)^2/w^2} + (1-\eta)\, \frac{\sqrt{4\ln 2}}{\sqrt{\pi}\, w}\, e^{-4\ln 2\,(x-c)^2/w^2}
$$

- $A_k$: area, $c_k$: position, $w_k$: full width at half maximum, $\eta_k$: Lorentzian fraction
- $b(x)$: straight line joining the heights $b_\mathrm{L}, b_\mathrm{R} \ge 0$ at the two ends of the range (never negative inside the range)

The constraints are $A_k \ge 0$ and the ranges of $c_k, w_k, \eta_k$ given in the peak table.

## Stage 1: spectrum-adapted EM (the EMPeaks approach)

Following the EMPeaks paper (Matsumura et al., 2019), the intensity is treated as "the number of counts that fell at each 2θ". The problem is solved as maximum likelihood estimation of a mixture distribution.

1. **E step**: The intensity at each point is divided among the components in proportion to their current values.
   $r_k(x) = A_k \mathrm{PV}_k(x) / \hat y(x)$
2. **M step**: For each component, only its assigned intensity $y(x)\,r_k(x)$ is used. The shape ($c_k, w_k, \eta_k$) is updated by maximum likelihood, and the area is set from the total assigned intensity.

The problem splits into small per-component problems. So it rarely falls into a local minimum, and it runs stably even when the initial values are somewhat off.

The difference from EMPeaks is the M step. The pseudo-Voigt M step in EMPeaks finds position and width as roots of equations, and searches η on a grid from 0.8 to 1.0. It cannot handle per-peak ranges. The XRD extension makes the M step a **bounded optimization** (L-BFGS-B) so that the ranges in the peak table are respected.

## Stage 2: bounded least squares

Starting from the EM result, all parameters are refined together by bounded least squares (scipy's `least_squares`, trust region reflective method).

$$
\min \sum_i \left(\frac{\hat y(x_i) - y_i}{\sigma_i}\right)^2, \qquad \sigma_i = \sqrt{\max(y_i, 1)}\ \ (\texttt{weights="poisson"})
$$

With `--weights none`, $\sigma_i = 1$ (ordinary least squares).

## Crystallinity

The curve values are summed over the points inside the fit range.

$$
X_\mathrm{c} = \frac{\sum_i \hat y_\mathrm{cryst}(x_i)}{\sum_i \hat y_\mathrm{cryst}(x_i) + \sum_i \hat y_\mathrm{amor}(x_i)}
$$

$\hat y_\mathrm{amor}$ includes the amorphous peaks and the linear background. Tails outside the range are not counted. With a constant step, this equals the ratio of integrated intensities.

## When processing many profiles

See "Processing steps" in [9. Fitting many profiles at once](./series). The reference (the result for the mean profile) is obtained from EM. From the second profile on, each result is obtained by least squares only, starting from the previous result.

## References

- T. Matsumura, N. Nagamura, S. Akaho, K. Nagata, Y. Ando, "Spectrum adapted expectation-maximization algorithm for high-throughput peak shift analysis", *Sci. Technol. Adv. Mater.* **20**, 733 (2019). [doi:10.1080/14686996.2019.1620123](https://doi.org/10.1080/14686996.2019.1620123)
- T. Matsumura et al., *Sci. Technol. Adv. Mater.: Methods* **1**, 45 (2021). [doi:10.1080/27660400.2021.1899449](https://doi.org/10.1080/27660400.2021.1899449)
- T. Matsumura et al., *Sci. Technol. Adv. Mater.: Methods* **3**, 2159753 (2023) (background model). [doi:10.1080/27660400.2022.2159753](https://doi.org/10.1080/27660400.2022.2159753)
- N. Nagamura et al., Vac. Surf. Sci. (Hyomen to Shinku) **64**, 382 (2021) (review in Japanese).
