# EMPeaks.XRD -- XRD extension of EMPeaks (unofficial)
# License: BSD-3-clause (see LICENSE at the repository root)
"""EMPeaks.XRD: constrained pseudo-Voigt fitting of XRD profiles and
crystallinity, built on the spectrum-adapted EM idea of EMPeaks.

    from EMPeaks import XRD
    model = XRD.XRDPeakModel(XRD.load_peaks("peaks.csv"), x_min=4, x_max=26)

Unofficial extension; not maintained by the EMPeaks authors.
"""
from .model import PeakSpec, XRDPeakModel, FitResult, CRYSTAL, AMORPHOUS
from .profiles import pseudo_voigt, gaussian, lorentzian
from .io import read_profile, read_series, load_peaks, save_peaks
from .series import fit_series, write_csv
from .peakfind import suggest_peaks

__version__ = "0.1.0"

__all__ = [
    "PeakSpec", "XRDPeakModel", "FitResult", "CRYSTAL", "AMORPHOUS",
    "pseudo_voigt", "gaussian", "lorentzian",
    "read_profile", "read_series", "load_peaks", "save_peaks",
    "fit_series", "write_csv", "suggest_peaks",
]
