# EMPeaks.XRD -- XRD extension of EMPeaks (unofficial)
# License: BSD-3-clause (see LICENSE at the repository root)
"""Synthetic polypropylene-like XRD profiles for examples and tests.

Nothing here is measured data.  Peak positions follow the alpha form of
isotactic polypropylene (Cu Kα 2θ values from the literature, converted to
the chosen X-ray energy); widths, shapes and intensities are made up.
"""
from __future__ import annotations

import numpy as np

from .model import PeakSpec, CRYSTAL, AMORPHOUS
from .profiles import pseudo_voigt, linear_background

HC_KEV_A = 12.398419843320026
CU_KA1 = 1.5406  # Å

# (hkl, Cu Kα 2θ in degrees, relative area)
PP_ALPHA = [
    ("110", 14.1, 1.00),
    ("040", 16.9, 0.75),
    ("130", 18.6, 0.55),
    ("111", 21.2, 0.40),
    ("131", 21.9, 0.45),
    ("150", 25.5, 0.10),
    ("060", 25.9, 0.06),
    ("220", 28.5, 0.08),
    ("041", 28.9, 0.04),
    ("200", 42.0, 0.05),
    ("231", 42.8, 0.04),
    ("161", 43.2, 0.03),
    ("202", 46.8, 0.02),
]
# broad amorphous halos (Cu Kα 2θ, FWHM in Cu 2θ degrees, relative area)
PP_AMORPHOUS = [("am1", 16.2, 7.0, 2.6), ("am2", 41.0, 12.0, 1.2)]


def convert_two_theta(two_theta_deg, wavelength_from, wavelength_to):
    """Convert 2θ between wavelengths (Bragg's law, same d)."""
    s = np.sin(np.radians(np.asarray(two_theta_deg) / 2.0)) * wavelength_to / wavelength_from
    return 2.0 * np.degrees(np.arcsin(np.clip(s, -1, 1)))


def wavelength(energy_kev):
    return HC_KEV_A / energy_kev


def pp_peaks(energy_kev: float = 15.0) -> list[PeakSpec]:
    """Peak table for PP alpha (13 crystalline + 2 amorphous) at the given energy."""
    lam = wavelength(energy_kev)
    peaks = []
    for hkl, tt, _ in PP_ALPHA:
        c = float(convert_two_theta(tt, CU_KA1, lam))
        peaks.append(PeakSpec(center=round(c, 3), fwhm=0.3, kind=CRYSTAL, name=f"c{hkl}"))
    for name, tt, w, _ in PP_AMORPHOUS:
        c = float(convert_two_theta(tt, CU_KA1, lam))
        w15 = w * lam / CU_KA1
        peaks.append(PeakSpec(center=round(c, 3), fwhm=round(w15, 3), kind=AMORPHOUS, name=name,
                              center_range=(c - 1.5, c + 1.5), fwhm_range=(1.5, 12.0)))
    return peaks


def pp_profile(x, crystallinity=0.45, total=9000.0, energy_kev=15.0, rng=None,
               shift=0.0, width=0.30, eta=0.4, noise=True, bg=(1.5, 0.5), window=(4.0, 26.0)):
    """One synthetic profile.  Returns (y, truth_dict).

    ``crystallinity`` is defined, like the fit, as crystalline / total of the
    noise-free curves summed inside ``window``.
    """
    rng = np.random.default_rng(rng)
    lam = wavelength(energy_kev)
    x = np.asarray(x, float)
    dx = np.median(np.diff(x))
    crystal = np.zeros_like(x)
    rel = np.array([a for _, _, a in PP_ALPHA])
    rel = rel / rel.sum()
    for (hkl, tt, _), r in zip(PP_ALPHA, rel):
        c = float(convert_two_theta(tt, CU_KA1, lam)) + shift
        w = width * (1 + 0.15 * (c - 8) / 10)
        crystal += r * pseudo_voigt(x, c, w, eta)
    amorph = np.zeros_like(x)
    ra = np.array([a for *_, a in PP_AMORPHOUS])
    ra = ra / ra.sum()
    for (name, tt, w, _), r in zip(PP_AMORPHOUS, ra):
        c = float(convert_two_theta(tt, CU_KA1, lam))
        amorph += r * pseudo_voigt(x, c, w * lam / CU_KA1, 0.2)
    line = linear_background(x, bg[0], bg[1], x.min(), x.max())
    # scale so the sums inside the fitting window give the requested crystallinity
    w = (x >= window[0]) & (x <= window[1])
    c_sum = crystal[w].sum()
    a_sum = amorph[w].sum()
    n_cr = crystallinity * total
    n_am = (1 - crystallinity) * total
    line_part = 0.15 * n_am
    y_c = crystal * (n_cr / c_sum)
    y_a = amorph * ((n_am - line_part) / a_sum) + line * (line_part / line[w].sum())
    y = y_c + y_a
    if noise:
        y = rng.poisson(np.clip(y, 0, None) * 10) / 10.0
    return y, {"crystallinity": crystallinity, "crystal": y_c, "amorphous": y_a, "dx": dx}


def pp_series(n=50, x=None, energy_kev=15.0, seed=0):
    """A synthetic depth series whose crystallinity changes smoothly 0.38 -> 0.52."""
    if x is None:
        x = np.round(np.arange(3.04, 30.0, 0.08), 2)
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 1, n)
    xc = 0.45 + 0.07 * np.sin(2 * np.pi * t)
    tot = 9000 * (1 + 0.03 * np.sin(4 * np.pi * t))
    Y, truth = [], []
    for k in range(n):
        y, tr = pp_profile(x, crystallinity=xc[k], total=tot[k], energy_kev=energy_kev, rng=rng)
        Y.append(y)
        truth.append(tr["crystallinity"])
    return x, np.array(Y), np.array(truth)
