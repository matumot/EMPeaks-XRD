# EMPeaks.XRD -- XRD extension of EMPeaks (unofficial)
# License: BSD-3-clause (see LICENSE at the repository root)
"""Peak and background shapes used by EMPeaks.XRD.

All peak shapes are normalized to unit area on the whole real line and are
parameterized by the full width at half maximum (FWHM), as in Origin's
``PsdVoigt1``:

    PV(x) = eta * L(x) + (1 - eta) * G(x)

``eta`` is the Lorentzian fraction (0 = pure Gaussian, 1 = pure Lorentzian).
"""
from __future__ import annotations

import numpy as np

_C_G = 4.0 * np.log(2.0)
_N_G = np.sqrt(_C_G / np.pi)


def gaussian(x, center, fwhm):
    """Unit-area Gaussian with the given FWHM."""
    return _N_G / fwhm * np.exp(-_C_G * ((x - center) / fwhm) ** 2)


def lorentzian(x, center, fwhm):
    """Unit-area Lorentzian with the given FWHM."""
    return (2.0 / (np.pi * fwhm)) / (1.0 + 4.0 * ((x - center) / fwhm) ** 2)


def pseudo_voigt(x, center, fwhm, eta):
    """Unit-area pseudo-Voigt; ``eta`` is the Lorentzian fraction (0..1)."""
    return eta * lorentzian(x, center, fwhm) + (1.0 - eta) * gaussian(x, center, fwhm)


def linear_background(x, left, right, x_min, x_max):
    """Straight line through (x_min, left) and (x_max, right).

    ``left`` and ``right`` are the background heights at the two ends of the
    fitting window; keeping both >= 0 keeps the whole line >= 0 in the window.
    """
    t = (x - x_min) / (x_max - x_min)
    return left * (1.0 - t) + right * t
