# EMPeaks.XRD -- XRD extension of EMPeaks (unofficial)
# License: BSD-3-clause (see LICENSE at the repository root)
"""First guess of crystalline peak positions from a profile."""
from __future__ import annotations

import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import find_peaks

from .model import PeakSpec, CRYSTAL


def suggest_peaks(x, y, n: int = 13, x_min=None, x_max=None, min_fwhm=0.1, max_fwhm=1.5,
                  center_tol=0.2, baseline_width_deg=2.0) -> list[PeakSpec]:
    """Return up to ``n`` crystalline PeakSpec from the most prominent peaks.

    A rolling-minimum baseline (``baseline_width_deg`` wide) is removed first,
    so broad amorphous halos do not count as peaks.  Amorphous peaks are not
    suggested: add them yourself (see the manual).
    """
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    m = np.ones_like(x, bool)
    if x_min is not None:
        m &= x >= x_min
    if x_max is not None:
        m &= x <= x_max
    x, y = x[m], y[m]
    dx = np.median(np.diff(x))
    size = max(3, int(round(baseline_width_deg / dx)) | 1)
    base = uniform_filter1d(minimum_filter1d(y, size, mode="nearest"), size, mode="nearest")
    s = y - base
    idx, prop = find_peaks(s, prominence=0.002 * max(s.max(), 1e-12), width=1)
    order = np.argsort(-prop["prominences"])[:n]
    peaks = []
    for j in sorted(idx[order]):
        k = list(idx).index(j)
        w = float(np.clip(prop["widths"][k] * dx, min_fwhm, max_fwhm))
        c = float(x[j])
        peaks.append(PeakSpec(center=round(c, 3), fwhm=round(w, 3), kind=CRYSTAL,
                              center_range=(c - center_tol, c + center_tol),
                              fwhm_range=(min_fwhm, max_fwhm)))
    for i, p in enumerate(peaks, 1):
        p.name = f"c{i:02d}"
    return peaks
