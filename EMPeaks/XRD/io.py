# EMPeaks.XRD -- XRD extension of EMPeaks (unofficial)
# License: BSD-3-clause (see LICENSE at the repository root)
"""Reading profiles and peak tables."""
from __future__ import annotations

import csv
import glob
import json
import os
from typing import Sequence

import numpy as np

from .model import PeakSpec


def read_profile(path):
    """Two-column text (2θ, intensity); lines starting with '#' are skipped."""
    a = np.loadtxt(path, comments="#")
    return a[:, 0], a[:, 1]


def read_series(pattern: str):
    """Read every file matching ``pattern`` (sorted by name).

    Returns (names, x, Y) where Y has one row per file.  All files must share
    the same 2θ grid.
    """
    files = sorted(glob.glob(pattern))
    if not files:
        raise FileNotFoundError(f"no file matches {pattern!r}")
    names, rows, x0 = [], [], None
    for f in files:
        x, y = read_profile(f)
        if x0 is None:
            x0 = x
        elif x.shape != x0.shape or not np.allclose(x, x0):
            raise ValueError(f"{f}: 2θ grid differs from {files[0]}")
        names.append(os.path.splitext(os.path.basename(f))[0])
        rows.append(y)
    return names, x0, np.array(rows)


_FIELDS = ["name", "kind", "center", "center_min", "center_max", "fwhm", "fwhm_min",
           "fwhm_max", "eta", "eta_min", "eta_max"]


def save_peaks(peaks: Sequence[PeakSpec], path):
    """Write a peak table (CSV, or JSON if the name ends with .json)."""
    rows = []
    for p in peaks:
        rows.append({"name": p.name, "kind": p.kind, "center": p.center,
                     "center_min": p.center_range[0], "center_max": p.center_range[1],
                     "fwhm": p.fwhm, "fwhm_min": p.fwhm_range[0], "fwhm_max": p.fwhm_range[1],
                     "eta": p.eta, "eta_min": p.eta_range[0], "eta_max": p.eta_range[1]})
    if str(path).endswith(".json"):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, ensure_ascii=False, indent=2)
        return
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=_FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})


def load_peaks(path) -> list[PeakSpec]:
    """Read a peak table written by :func:`save_peaks` (or by hand).

    Only ``center`` and ``fwhm`` are required.  Missing limits use the
    defaults: center ±0.2, FWHM 0.1–1.5, eta 0–1, kind 'crystal'.
    """
    if str(path).endswith(".json"):
        with open(path, encoding="utf-8") as fh:
            rows = json.load(fh)
    else:
        with open(path, newline="", encoding="utf-8-sig") as fh:
            rows = [r for r in csv.DictReader(fh) if any((v or "").strip() for v in r.values())]
    peaks = []
    for r in rows:
        def num(key, default=None):
            v = r.get(key)
            if v is None or str(v).strip() == "":
                return default
            return float(v)

        kw = {"center": num("center"), "fwhm": num("fwhm"),
              "kind": (r.get("kind") or "crystal").strip(),
              "name": (r.get("name") or "").strip()}
        if num("center_min") is not None:
            kw["center_range"] = (num("center_min"), num("center_max"))
        if num("fwhm_min") is not None:
            kw["fwhm_range"] = (num("fwhm_min"), num("fwhm_max"))
        if num("eta") is not None:
            kw["eta"] = num("eta")
        if num("eta_min") is not None:
            kw["eta_range"] = (num("eta_min"), num("eta_max"))
        peaks.append(PeakSpec(**kw))
    return peaks
