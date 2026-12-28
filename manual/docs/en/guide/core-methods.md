---
title: "Choosing a peak fitting method: EM, deterministic annealing, least squares"
description: "How to choose a fitting method in EMPeaks: the spectrum-adapted EM algorithm, random restarts, deterministic annealing to select the number of peaks, and least-squares refinement."
---

# 4. Choosing a fitting method

Use the `method` argument of `fit(x, y, method=...)` to choose the fitting method.

| `method` | What it does | When to use |
|---|---|---|
| `"adapted_em"` (default) | Spectrum-adapted EM | Use this in most cases |
| `"smart"` | (1) `trial` EM runs from random initial values → (2) EM from the best one → (3) final refinement by least squares | When you want a careful fit of one profile |
| `"deterministic_annealing"` | Deterministic annealing with a Dirichlet prior. Sets the mixing ratio of unneeded peaks to 0 | When the number of peaks is unknown |
| `"leastsq"` | Least squares | To refine an EM result |
| `"l2div"` | Minimization of the L2 divergence | |

## How spectrum-adapted EM works

1. **E step**: Split the intensity at each point among the current components (peaks and background), in proportion to their values.
2. **M step**: For each component, update its shape and mixing ratio using only the intensity assigned to it.
3. Repeat until the change in log-likelihood is smaller than `r_eps` (at most `max_iter` times).

The problem splits into small problems, one per component. So it is more robust to initial values and faster than least squares, which moves all parameters at once.

## Several trials from random initial values (sampling)

```python
info = gmm.sampling(x, y, trial=20)
```

This runs EM `trial` times, each from different random initial values, and keeps the result with the highest likelihood (`criteria="likelihood"`). If the Rust computation part is installed, the trials run in parallel.

## Choosing the number of peaks automatically (deterministic annealing)

Set the number of peaks `K` generously. The Dirichlet prior drives the mixing ratio of unneeded peaks to 0.

```python
gmm = GaussianMixture.GaussianMixtureModel(K=10, background="linear")
gmm.Dirichlet_alpha = 0.5      # values below 1 promote sparsity
gmm.deterministic_annealing(x, y)
```

For details, see Matsumura et al., STAM Methods 4, 2373046 (2024).

## Computation core (Rust and Python)

Since v3.0, the EM computation runs in Rust (`empeaks_rust_core`). If you install from the wheel, it is used automatically. To use the original computation written in Python, switch with an environment variable.

```powershell
$env:EMPEAKS_BACKEND = "python"
```

`auto` (default) uses Rust if the Rust part is available, and Python otherwise.

::: info Computation in the XRD extension
The XRD extension (`EMPeaks.XRD`) currently computes in Python only (numpy and scipy). It is not affected by `EMPEAKS_BACKEND`.
:::
