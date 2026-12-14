"""Figures for the manual.  Synthetic data only (no measured data).

    python manual/scripts/make_figures.py manual/docs/public/img
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from EMPeaks.XRD import XRDPeakModel, fit_series
from EMPeaks.XRD.synth import pp_series, pp_peaks, pp_profile

out = sys.argv[1] if len(sys.argv) > 1 else "img"
os.makedirs(out, exist_ok=True)

# 1. one profile
x = np.round(np.arange(3.04, 30.0, 0.08), 2)
y, truth = pp_profile(x, crystallinity=0.45, rng=3)
m = XRDPeakModel(pp_peaks(), 4.0, 26.0)
r = m.fit(x, y)
ax = m.plot(x, y, title=f"synthetic profile: fit {r.crystallinity:.3f} (true 0.450)")
ax.figure.set_size_inches(9, 4.6)
ax.figure.tight_layout()
ax.figure.savefig(os.path.join(out, "fit_one.png"), dpi=120)
plt.close(ax.figure)

# 2. series: free vs fixed amorphous shape
x, Y, tr = pp_series(n=60, seed=0)
_, free = fit_series(x, Y, XRDPeakModel(pp_peaks(), 4.0, 26.0))
_, fixed = fit_series(x, Y, XRDPeakModel(pp_peaks(), 4.0, 26.0), fix_amorphous_shape=True)
fig, ax = plt.subplots(figsize=(9, 3.8))
i = np.arange(1, len(tr) + 1)
ax.plot(i, tr, "-", color="0.3", lw=1, label="true")
ax.plot(i, [q.crystallinity for q in free], "o", ms=3.5, label="amorphous shape free")
ax.plot(i, [q.crystallinity for q in fixed], "s", ms=3.5, mfc="none", label="amorphous shape fixed")
ax.set_xlabel("profile index")
ax.set_ylabel("crystallinity")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(out, "series.png"), dpi=120)
plt.close(fig)

# 3. what the constraints mean
from EMPeaks.XRD.profiles import pseudo_voigt
xx = np.linspace(9, 11, 800)
fig, ax = plt.subplots(figsize=(8, 3.4))
for eta, ls in ((0.0, "-"), (0.5, "--"), (1.0, ":")):
    ax.plot(xx, pseudo_voigt(xx, 10.0, 0.3, eta), ls, label=f"eta = {eta:.1f}")
ax.axvspan(9.8, 10.2, color="#1f77b4", alpha=0.08, label="center range (±0.2°)")
ax.annotate("", xy=(10.15, 1.57), xytext=(9.85, 1.57), arrowprops=dict(arrowstyle="<->"))
ax.text(10.0, 1.65, "FWHM", ha="center")
ax.set_xlabel("2θ (deg)")
ax.set_ylabel("unit-area pseudo-Voigt")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(out, "pseudo_voigt.png"), dpi=120)
plt.close(fig)
print("figures ->", out)
