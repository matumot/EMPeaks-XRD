"""Figures of the EMPeaks core models for the manual (synthetic data only).

    PYTHONPATH=. python manual/scripts/make_core_figures.py manual/docs/public/img
"""
import os, sys, contextlib, io
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from EMPeaks import GaussianMixture, PseudoVoigtMixture

out = sys.argv[1] if len(sys.argv) > 1 else "img"
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(0)
x = np.linspace(280, 295, 600)                     # binding energy (eV), XPS-like
truth = 3000 * np.exp(-(x - 284.6) ** 2 / (2 * 0.45 ** 2)) + 1200 * np.exp(-(x - 286.3) ** 2 / (2 * 0.55 ** 2)) \
      + 500 * np.exp(-(x - 288.8) ** 2 / (2 * 0.6 ** 2)) + 40 + 15 * (x - 280)
y = rng.poisson(truth).astype(float)

gmm = GaussianMixture.GaussianMixtureModel(K=3, background="linear")
with contextlib.redirect_stdout(io.StringIO()):
    gmm.sampling(x, y, trial=5)
    gmm.fit(x, y)
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.plot(x, y, ".", ms=3, color="0.4", label="data (synthetic)")
xx = np.linspace(x.min(), x.max(), 1500)
tot = gmm.predict(xx) * gmm.N_tot
ax.plot(xx, tot, color="#d62728", lw=1.6, label="GMM + linear background")
for k in range(gmm.K):
    comp = gmm.pi[k] * gmm.model[k].predict(xx) * gmm.N_tot
    ax.plot(xx, comp, lw=1, label=f"peak {k + 1}: {gmm.model[k].mu:.2f}")
bg = sum(gmm.pi[k] * gmm.model[k].predict(xx) for k in range(gmm.K, gmm.K_all)) * gmm.N_tot
ax.plot(xx, bg, "--", lw=1, color="0.5", label="background")
ax.set_xlabel("energy (eV)"); ax.set_ylabel("intensity"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(out, "core_gmm.png"), dpi=120)
print("GMM centers:", sorted(round(m.mu, 3) for m in gmm.model[:gmm.K]))
