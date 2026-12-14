# EMPeaks.XRD -- XRD extension of EMPeaks (unofficial)
# License: BSD-3-clause (see LICENSE at the repository root)
"""Fitting a whole series of profiles (depth scan, time series, ...)."""
from __future__ import annotations

import csv
import time
from typing import Callable, Sequence

import numpy as np

from .model import XRDPeakModel, FitResult, AMORPHOUS


def fit_series(x, Y, model: XRDPeakModel, names: Sequence[str] | None = None,
               reference_em_iter: int = 80, warm_start: bool = True,
               guard: bool = True, fix_amorphous_shape: bool = False,
               min_total_fraction: float = 0.3,
               progress: Callable[[int, int, FitResult], None] | None = None):
    """Fit every row of ``Y`` (one profile per row) on the common grid ``x``.

    1. The mean profile is fitted first (EM + least squares).  Its result is
       the *reference*.
    2. Each profile is then fitted by least squares, starting from the
       previous profile's result (``warm_start``) or from the reference.
    3. With ``guard``, a profile whose warm start ends worse than a start
       from the reference is refitted from the reference, so a single bad
       local minimum does not propagate down the series.
    4. With ``fix_amorphous_shape``, the amorphous peaks keep the reference
       position, width and shape; only their areas change.  This removes most
       of the crystalline/amorphous trade-off between neighbouring profiles.

    5. Profiles whose total intensity in the window is below
       ``min_total_fraction`` × the median total (e.g. the beam is off the
       sample) are skipped: their result has ``success=False`` and NaN
       values, and they are left out of the mean profile.

    Returns (reference_result, list_of_results).
    """
    Y = np.atleast_2d(np.asarray(Y, float))
    if names is None:
        names = [f"{i:05d}" for i in range(len(Y))]
    win = (np.asarray(x) >= model.x_min) & (np.asarray(x) <= model.x_max)
    totals = np.clip(Y[:, win], 0, None).sum(axis=1)
    keep = totals >= min_total_fraction * np.median(totals)
    if not keep.any():
        raise ValueError("every profile is below min_total_fraction of the median total")
    ref = model.copy()
    scale_ref = Y[keep].mean(axis=0)
    ref_res = ref.fit(x, scale_ref, em_iter=reference_em_iter)
    if fix_amorphous_shape:
        ref.fix_shapes((AMORPHOUS,))

    results = []
    prev = None
    for i, y in enumerate(Y):
        t0 = time.perf_counter()
        if not keep[i]:
            res = _skipped(ref_res, names[i], f"skipped: total {totals[i]:.4g} < "
                           f"{min_total_fraction:g} x median {np.median(totals):.4g}")
            results.append(res)
            if progress:
                progress(i, len(Y), res)
            continue
        start = _scaled(ref, scale_ref, y, x) if (prev is None or not warm_start) else prev.copy()
        start.fit_lsq(x, y)
        best = start
        res = best.result(x, y)
        if guard and warm_start and prev is not None:
            alt = _scaled(ref, scale_ref, y, x)
            alt.fit_lsq(x, y)
            alt_res = alt.result(x, y)
            if alt_res.chi2_reduced < res.chi2_reduced * (1 - 1e-6):
                best, res = alt, alt_res
        res.seconds = time.perf_counter() - t0
        res.message = names[i]
        results.append(res)
        prev = best
        if progress:
            progress(i, len(Y), res)
    return ref_res, results


def _skipped(template: FitResult, name: str, why: str) -> FitResult:
    nan = float("nan")
    peaks = [{**p, "area": nan, "center": nan, "fwhm": nan, "eta": nan, "window_sum": nan}
             for p in template.peaks]
    return FitResult(x_min=template.x_min, x_max=template.x_max, peaks=peaks,
                     background={"left": nan, "right": nan}, crystal_sum=nan, amorphous_sum=nan,
                     crystallinity=nan, chi2_reduced=nan, r_wp=nan, n_points=0, success=False,
                     message=f"{name} {why}", seconds=0.0, kinds=list(template.kinds))


def _scaled(ref: XRDPeakModel, y_ref, y, x) -> XRDPeakModel:
    """Copy of ``ref`` with all areas scaled to the total of ``y``."""
    m = ref.copy()
    _, yw_ref = m.window(x, y_ref)
    _, yw = m.window(x, y)
    s = max(np.clip(yw, 0, None).sum(), 1e-12) / max(np.clip(yw_ref, 0, None).sum(), 1e-12)
    for p in m.peaks:
        p.area = (p.area or 0.0) * s
    m.bg_left *= s
    m.bg_right *= s
    return m


def write_csv(results: Sequence[FitResult], path, names: Sequence[str] | None = None):
    """One row per profile: crystallinity, sums, fit quality and every peak parameter."""
    rows = []
    for i, r in enumerate(results):
        row = {"index": i, "name": names[i] if names else r.message}
        row.update(r.to_row())
        rows.append(row)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
