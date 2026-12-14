# EMPeaks.XRD -- XRD extension of EMPeaks (unofficial)
# License: BSD-3-clause (see LICENSE at the repository root)
"""XRD profile model: constrained pseudo-Voigt peaks + linear background.

Fitting is done in two stages:

1. **Spectrum-adapted EM** (the idea of EMPeaks, Matsumura et al., STAM 2019):
   the intensity is treated as a histogram of counts, each data point is
   shared among the components in proportion to their current share
   (E-step), and each component's shape is updated from its own share alone
   (M-step).  Here the M-step honours per-peak bounds (position window, FWHM
   range, Lorentzian fraction range), which the other EMPeaks models do not
   offer.
2. **Bounded least squares** (scipy ``least_squares``, trust-region
   reflective) started from the EM result, to polish all parameters together.

Peaks are labelled ``crystal`` or ``amorphous``; the linear background is
counted as amorphous (e.g. 13 crystalline + 2 amorphous peaks + a straight
line for polypropylene).
"""
from __future__ import annotations

import copy
import time
from dataclasses import dataclass, field, asdict
from typing import Iterable, Sequence

import numpy as np
from scipy import optimize

from .profiles import pseudo_voigt, linear_background

CRYSTAL = "crystal"
AMORPHOUS = "amorphous"


@dataclass
class PeakSpec:
    """One peak and its constraints.

    center_range, fwhm_range and eta_range are (low, high).  Setting
    low == high fixes that parameter.
    """

    center: float
    fwhm: float
    kind: str = CRYSTAL
    name: str = ""
    center_range: tuple[float, float] | None = None
    fwhm_range: tuple[float, float] = (0.1, 1.5)
    eta: float = 0.5
    eta_range: tuple[float, float] = (0.0, 1.0)
    area: float | None = None  # initial area; None = estimated from data

    def __post_init__(self):
        if self.kind not in (CRYSTAL, AMORPHOUS):
            raise ValueError(f"kind must be '{CRYSTAL}' or '{AMORPHOUS}', not {self.kind!r}")
        if self.center_range is None:
            self.center_range = (self.center - 0.2, self.center + 0.2)
        self.center_range = tuple(float(v) for v in self.center_range)
        self.fwhm_range = tuple(float(v) for v in self.fwhm_range)
        self.eta_range = tuple(float(v) for v in self.eta_range)
        self.center = float(np.clip(self.center, *self.center_range))
        self.fwhm = float(np.clip(self.fwhm, *self.fwhm_range))
        self.eta = float(np.clip(self.eta, *self.eta_range))

    def bounds(self):
        """Bounds for (area, center, fwhm, eta)."""
        return [(0.0, np.inf), self.center_range, self.fwhm_range, self.eta_range]


@dataclass
class FitResult:
    """Result of one profile fit."""

    x_min: float
    x_max: float
    peaks: list[dict]
    background: dict
    crystal_sum: float
    amorphous_sum: float
    crystallinity: float
    chi2_reduced: float
    r_wp: float
    n_points: int
    success: bool
    message: str
    seconds: float
    kinds: list[str] = field(default_factory=list)

    def to_row(self) -> dict:
        """Flat dict for one CSV row."""
        row = {
            "crystallinity": self.crystallinity,
            "crystal_sum": self.crystal_sum,
            "amorphous_sum": self.amorphous_sum,
            "chi2_reduced": self.chi2_reduced,
            "r_wp": self.r_wp,
            "success": self.success,
            "seconds": self.seconds,
            "bg_left": self.background["left"],
            "bg_right": self.background["right"],
        }
        for i, p in enumerate(self.peaks):
            tag = p["name"] or f"p{i + 1:02d}"
            for key in ("area", "center", "fwhm", "eta"):
                row[f"{tag}_{key}"] = p[key]
        return row

    def to_dict(self) -> dict:
        return asdict(self)


class XRDPeakModel:
    """Constrained pseudo-Voigt mixture with a linear background.

    Parameters
    ----------
    peaks : list of PeakSpec
    x_min, x_max : fitting window (data outside it are ignored)
    weights : 'poisson' (1/sqrt(y)), or 'none' for plain least squares
    background : 'linear' or 'none'
    """

    def __init__(self, peaks: Sequence[PeakSpec], x_min: float, x_max: float,
                 weights: str = "poisson", background: str = "linear"):
        if background not in ("linear", "none"):
            raise ValueError("background must be 'linear' or 'none'")
        self.peaks = [copy.deepcopy(p) for p in peaks]
        self.x_min = float(x_min)
        self.x_max = float(x_max)
        self.weights = weights
        self.background = background
        self.bg_left = 0.0
        self.bg_right = 0.0
        self._areas_set = all(p.area is not None for p in self.peaks)

    # ------------------------------------------------------------------ utils
    @property
    def K(self) -> int:
        return len(self.peaks)

    def window(self, x, y):
        x = np.asarray(x, float)
        y = np.asarray(y, float)
        m = (x >= self.x_min) & (x <= self.x_max) & np.isfinite(y)
        return x[m], y[m]

    def components(self, x) -> np.ndarray:
        """Array (K [+1], len(x)): each peak, then the background if any."""
        x = np.asarray(x, float)
        rows = [(p.area or 0.0) * pseudo_voigt(x, p.center, p.fwhm, p.eta) for p in self.peaks]
        if self.background == "linear":
            rows.append(linear_background(x, self.bg_left, self.bg_right, self.x_min, self.x_max))
        return np.array(rows)

    def predict(self, x) -> np.ndarray:
        return self.components(x).sum(axis=0)

    def crystal_part(self, x):
        x = np.asarray(x, float)
        out = np.zeros_like(x)
        for p in self.peaks:
            if p.kind == CRYSTAL:
                out += (p.area or 0.0) * pseudo_voigt(x, p.center, p.fwhm, p.eta)
        return out

    def amorphous_part(self, x):
        return self.predict(x) - self.crystal_part(x)

    # ------------------------------------------------------- initial guesses
    def _init_areas(self, x, y):
        """Rough areas from the data height at each peak position."""
        y = np.clip(y, 0, None)
        floor = np.percentile(y, 5)
        if self.background == "linear":
            self.bg_left = self.bg_right = max(floor * 0.5, 0.0)
        for p in self.peaks:
            if p.area is None:
                h = np.interp(p.center, x, y) - (floor if p.kind == CRYSTAL else 0.5 * floor)
                h = max(h, 0.05 * max(y.max(), 1e-12))
                p.area = h * p.fwhm * 1.06
        # scale all so the model matches the data sum
        total = self.predict(x).sum()
        if total > 0:
            s = y.sum() / total
            for p in self.peaks:
                p.area *= s
            self.bg_left *= s
            self.bg_right *= s
        self._areas_set = True

    # ------------------------------------------------------------- EM stage
    def fit_em(self, x, y, max_iter: int = 60, tol: float = 1e-6, verbose: bool = False):
        """Spectrum-adapted EM with bounded M-steps.  Returns the log-likelihood history."""
        x, y = self.window(x, y)
        y = np.clip(y, 0.0, None)
        if not self._areas_set:
            self._init_areas(x, y)
        u = (x - self.x_min) / (self.x_max - self.x_min)
        history = []
        for it in range(max_iter):
            comps = self.components(x)
            total = comps.sum(axis=0) + 1e-300
            ll = float(np.sum(y * np.log(total / total.sum())))
            history.append(ll)
            if verbose:
                print(f"EM {it:3d}  logL = {ll:.6e}")
            if it > 2 and abs(history[-1] - history[-2]) <= tol * abs(history[-2]):
                break
            share = y * comps / total  # E-step
            for k, p in enumerate(self.peaks):
                self._m_step_peak(p, x, share[k])
            if self.background == "linear":
                self._m_step_background(u, share[-1])
        return history

    @staticmethod
    def _m_step_peak(p: PeakSpec, x, w):
        n = w.sum()
        if n <= 0:
            p.area = 0.0
            return
        free = []
        lo, hi, x0 = [], [], []
        for name, rng in (("center", p.center_range), ("fwhm", p.fwhm_range), ("eta", p.eta_range)):
            if rng[1] > rng[0]:
                free.append(name)
                lo.append(rng[0])
                hi.append(rng[1])
                x0.append(getattr(p, name))

        def shape(vals):
            q = {"center": p.center, "fwhm": p.fwhm, "eta": p.eta}
            q.update(zip(free, vals))
            return q

        def nll(vals):
            q = shape(vals)
            f = pseudo_voigt(x, q["center"], q["fwhm"], q["eta"])
            return -np.sum(w * np.log(f / f.sum() + 1e-300))

        if free:
            res = optimize.minimize(nll, x0, method="L-BFGS-B", bounds=list(zip(lo, hi)),
                                    options={"maxiter": 30})
            for name, v in zip(free, res.x):
                setattr(p, name, float(v))
        f = pseudo_voigt(x, p.center, p.fwhm, p.eta)
        p.area = float(n / f.sum())

    def _m_step_background(self, u, w):
        n = w.sum()
        if n <= 0:
            self.bg_left = self.bg_right = 0.0
            return

        def nll(t):
            f = (1 - t) * (1 - u) + t * u
            return -np.sum(w * np.log(f / f.sum() + 1e-300))

        t = optimize.minimize_scalar(nll, bounds=(0.0, 1.0), method="bounded").x
        f = (1 - t) * (1 - u) + t * u
        s = n / f.sum()
        self.bg_left, self.bg_right = float((1 - t) * s), float(t * s)

    # ------------------------------------------------------ least squares
    def _pack(self):
        vals, lo, hi, slots = [], [], [], []
        for k, p in enumerate(self.peaks):
            for name, (a, b) in zip(("area", "center", "fwhm", "eta"), p.bounds()):
                if b > a:
                    v = float(np.clip(getattr(p, name), a, b))
                    if name == "area":
                        v = max(v, 1e-9)
                    vals.append(v)
                    lo.append(a)
                    hi.append(b)
                    slots.append((k, name))
        if self.background == "linear":
            for name in ("bg_left", "bg_right"):
                vals.append(max(getattr(self, name), 1e-9))
                lo.append(0.0)
                hi.append(np.inf)
                slots.append((-1, name))
        return np.array(vals), np.array(lo), np.array(hi), slots

    def _unpack(self, vals, slots):
        for v, (k, name) in zip(vals, slots):
            if k < 0:
                setattr(self, name, float(v))
            else:
                setattr(self.peaks[k], name, float(v))

    def fit_lsq(self, x, y, max_nfev: int = 2000):
        x, y = self.window(x, y)
        if not self._areas_set:
            self._init_areas(x, y)
        sigma = self._sigma(y)
        v0, lo, hi, slots = self._pack()
        # keep the start strictly inside the box
        span = np.where(np.isfinite(hi - lo), hi - lo, 1.0)
        v0 = np.clip(v0, lo + 1e-9 * span, np.where(np.isfinite(hi), hi - 1e-9 * span, np.inf))

        def resid(v):
            self._unpack(v, slots)
            return (self.predict(x) - y) / sigma

        res = optimize.least_squares(resid, v0, bounds=(lo, hi), method="trf",
                                     x_scale="jac", max_nfev=max_nfev)
        self._unpack(res.x, slots)
        return res

    def _sigma(self, y):
        if self.weights == "poisson":
            return np.sqrt(np.clip(y, max(1.0, 0.01 * np.median(np.abs(y))), None))
        return np.ones_like(y)

    # ------------------------------------------------------------- driver
    def fit(self, x, y, em_iter: int = 60, lsq: bool = True, verbose: bool = False) -> FitResult:
        """EM (``em_iter`` > 0) then bounded least squares (``lsq``)."""
        t0 = time.perf_counter()
        message = ""
        success = True
        if em_iter > 0:
            self.fit_em(x, y, max_iter=em_iter, verbose=verbose)
        if lsq:
            res = self.fit_lsq(x, y)
            success = bool(res.success)
            message = str(res.message)
        return self.result(x, y, seconds=time.perf_counter() - t0, success=success, message=message)

    def result(self, x, y, seconds=0.0, success=True, message="") -> FitResult:
        xw, yw = self.window(x, y)
        model = self.predict(xw)
        crystal = self.crystal_part(xw)
        c_sum = float(crystal.sum())
        a_sum = float((model - crystal).sum())
        sigma = self._sigma(yw)
        n_free = len(self._pack()[0])
        dof = max(len(yw) - n_free, 1)
        chi2 = float(np.sum(((model - yw) / sigma) ** 2) / dof)
        w = 1.0 / sigma ** 2
        r_wp = float(np.sqrt(np.sum(w * (model - yw) ** 2) / max(np.sum(w * yw ** 2), 1e-300)))
        peaks = []
        for p in self.peaks:
            peaks.append({"name": p.name, "kind": p.kind, "area": p.area, "center": p.center,
                          "fwhm": p.fwhm, "eta": p.eta,
                          "window_sum": float(((p.area or 0) * pseudo_voigt(xw, p.center, p.fwhm, p.eta)).sum())})
        return FitResult(
            x_min=self.x_min, x_max=self.x_max, peaks=peaks,
            background={"left": self.bg_left, "right": self.bg_right},
            crystal_sum=c_sum, amorphous_sum=a_sum,
            crystallinity=c_sum / (c_sum + a_sum) if (c_sum + a_sum) > 0 else float("nan"),
            chi2_reduced=chi2, r_wp=r_wp, n_points=len(yw), success=success,
            message=message, seconds=seconds, kinds=[p.kind for p in self.peaks])

    # ------------------------------------------------------------ helpers
    def copy(self) -> "XRDPeakModel":
        return copy.deepcopy(self)

    def fix_shapes(self, kinds: Iterable[str] = (AMORPHOUS,)):
        """Fix center, FWHM and eta of the peaks of the given kinds (areas stay free)."""
        kinds = set(kinds)
        for p in self.peaks:
            if p.kind in kinds:
                p.center_range = (p.center, p.center)
                p.fwhm_range = (p.fwhm, p.fwhm)
                p.eta_range = (p.eta, p.eta)
        return self

    def plot(self, x, y, ax=None, title=None, show_components=True):
        import matplotlib.pyplot as plt

        xw, yw = self.window(x, y)
        if ax is None:
            _, ax = plt.subplots(figsize=(8, 4.5))
        xf = np.linspace(self.x_min, self.x_max, 2000)
        ax.plot(xw, yw, "o", ms=3, mfc="none", color="0.35", label="data")
        ax.plot(xf, self.predict(xf), color="#d62728", lw=1.6, label="fit (total)")
        ax.plot(xf, self.crystal_part(xf), color="#1f77b4", lw=1.2, label="crystalline")
        ax.plot(xf, self.amorphous_part(xf), color="#ff7f0e", lw=1.2, label="amorphous + background")
        if show_components:
            for p in self.peaks:
                ax.plot(xf, p.area * pseudo_voigt(xf, p.center, p.fwhm, p.eta),
                        lw=0.6, color="#1f77b4" if p.kind == CRYSTAL else "#ff7f0e", alpha=0.5)
        ax.plot(xw, yw - self.predict(xw), lw=0.8, color="0.6", label="residual")
        ax.set_xlabel("2θ (deg)")
        ax.set_ylabel("intensity")
        if title:
            ax.set_title(title)
        ax.legend(fontsize=8)
        return ax
