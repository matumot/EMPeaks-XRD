import numpy as np

from EMPeaks.XRD import XRDPeakModel, PeakSpec, fit_series, pseudo_voigt, load_peaks, save_peaks
from EMPeaks.XRD.synth import pp_series, pp_peaks


def test_pseudo_voigt_unit_area():
    x = np.linspace(-200, 200, 400001)
    for eta in (0.0, 0.3, 1.0):
        area = np.trapezoid(pseudo_voigt(x, 0.0, 0.5, eta), x)
        assert abs(area - 1.0) < 2e-3


def test_constraints_are_respected():
    x = np.arange(4, 26, 0.08)
    y = 50 * pseudo_voigt(x, 10.0, 0.4, 0.3) + 5
    p = PeakSpec(center=10.3, fwhm=1.0, center_range=(10.25, 10.35), fwhm_range=(0.1, 1.5))
    m = XRDPeakModel([p], 4, 26)
    r = m.fit(x, y)
    c = r.peaks[0]["center"]
    assert 10.25 - 1e-9 <= c <= 10.35 + 1e-9
    assert 0.1 - 1e-9 <= r.peaks[0]["fwhm"] <= 1.5 + 1e-9
    assert 0.0 <= r.peaks[0]["eta"] <= 1.0


def test_single_peak_recovered():
    x = np.arange(4, 26, 0.02)
    y = 80 * pseudo_voigt(x, 12.0, 0.3, 0.4) + 2.0
    m = XRDPeakModel([PeakSpec(center=12.1, fwhm=0.5)], 4, 26, weights="none")
    r = m.fit(x, y)
    p = r.peaks[0]
    assert abs(p["center"] - 12.0) < 1e-3
    assert abs(p["fwhm"] - 0.3) < 1e-3
    assert abs(p["eta"] - 0.4) < 1e-2
    assert abs(p["area"] - 80) < 0.5


def test_synthetic_series_crystallinity():
    x, Y, truth = pp_series(n=6, seed=1)
    m = XRDPeakModel(pp_peaks(), 4.0, 26.0)
    _, res = fit_series(x, Y, m, fix_amorphous_shape=True)
    c = np.array([r.crystallinity for r in res])
    assert np.max(np.abs(c - truth)) < 0.04


def test_peak_table_roundtrip(tmp_path):
    peaks = pp_peaks()
    for ext in ("csv", "json"):
        path = tmp_path / f"peaks.{ext}"
        save_peaks(peaks, path)
        back = load_peaks(path)
        assert [p.kind for p in back] == [p.kind for p in peaks]
        assert np.allclose([p.center for p in back], [p.center for p in peaks], atol=1e-4)
