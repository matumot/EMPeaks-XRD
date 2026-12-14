# EMPeaks.XRD -- XRD extension of EMPeaks (unofficial)
# License: BSD-3-clause (see LICENSE at the repository root)
"""Command line: empeaks xrd {suggest, fit, series, example, demo}."""
from __future__ import annotations

import argparse
import json
import os

import numpy as np


def _model(args, peaks):
    from .model import XRDPeakModel
    return XRDPeakModel(peaks, x_min=args.x_min, x_max=args.x_max, weights=args.weights)


def cmd_suggest(args):
    from .io import read_profile, read_series, save_peaks
    from .peakfind import suggest_peaks
    if any(ch in args.data for ch in "*?["):
        _, x, Y = read_series(args.data)
        y = Y.mean(axis=0)
    else:
        x, y = read_profile(args.data)
    peaks = suggest_peaks(x, y, n=args.n, x_min=args.x_min, x_max=args.x_max)
    save_peaks(peaks, args.output)
    print(f"{len(peaks)} crystalline peaks -> {args.output}")
    print("Add the amorphous peaks (kind = amorphous) to this table before fitting.")


def cmd_fit(args):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .io import read_profile, load_peaks
    x, y = read_profile(args.data)
    m = _model(args, load_peaks(args.peaks))
    res = m.fit(x, y, em_iter=args.em_iter)
    print(f"crystallinity = {res.crystallinity:.4f}   chi2_red = {res.chi2_reduced:.3f}   "
          f"Rwp = {res.r_wp:.4f}   {res.seconds:.2f} s")
    for p in res.peaks:
        print(f"  {p['name']:>6s} {p['kind']:9s} center {p['center']:8.3f}  fwhm {p['fwhm']:6.3f}  "
              f"eta {p['eta']:5.2f}  area {p['area']:10.3f}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(res.to_dict(), fh, ensure_ascii=False, indent=2)
    if args.plot:
        ax = m.plot(x, y, title=os.path.basename(args.data) + f"   crystallinity {res.crystallinity:.3f}")
        ax.figure.tight_layout()
        ax.figure.savefig(args.plot, dpi=150)
        plt.close(ax.figure)


def cmd_series(args):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .io import read_series, load_peaks
    from .series import fit_series, write_csv
    names, x, Y = read_series(args.data)
    if args.limit:
        names, Y = names[: args.limit], Y[: args.limit]
    m = _model(args, load_peaks(args.peaks))

    def progress(i, n, r):
        if i % max(1, n // 20) == 0 or i == n - 1:
            print(f"  {i + 1:5d}/{n}  {names[i]}  crystallinity {r.crystallinity:.4f}  "
                  f"chi2 {r.chi2_reduced:.2f}  {r.seconds:.2f} s", flush=True)

    print(f"{len(Y)} profiles, window {args.x_min}-{args.x_max} deg")
    _, results = fit_series(x, Y, m, names=names, guard=not args.no_guard,
                            fix_amorphous_shape=args.fix_amorphous_shape,
                            min_total_fraction=args.min_total, progress=progress)
    write_csv(results, args.output, names)
    total = sum(r.seconds for r in results)
    print(f"done: {total:.1f} s in all, {total / len(results):.3f} s per profile -> {args.output}")
    if args.plot:
        c = np.array([r.crystallinity for r in results])
        fig, ax = plt.subplots(figsize=(8, 3.5))
        ax.plot(c, ".", ms=3)
        ax.set_xlabel("profile index")
        ax.set_ylabel("crystallinity")
        fig.tight_layout()
        fig.savefig(args.plot, dpi=150)


def cmd_example(args):
    from .synth import pp_series, pp_peaks
    from .io import save_peaks
    os.makedirs(os.path.join(args.folder, "profiles"), exist_ok=True)
    x, Y, truth = pp_series(n=args.n, seed=args.seed)
    for i, y in enumerate(Y, 1):
        path = os.path.join(args.folder, "profiles", f"synth_{i:04d}.txt")
        np.savetxt(path, np.c_[x, y], fmt=["%.2f", "%.6e"], delimiter="\t",
                   header=f"synth_{i:04d}  synthetic PP-like profile, true crystallinity {truth[i - 1]:.4f}")
    save_peaks(pp_peaks(), os.path.join(args.folder, "peaks.csv"))
    np.savetxt(os.path.join(args.folder, "truth.csv"), np.c_[np.arange(1, len(truth) + 1), truth],
               fmt=["%d", "%.6f"], delimiter=",", header="index,crystallinity", comments="")
    print(f"{len(Y)} synthetic profiles -> {os.path.join(args.folder, 'profiles')}")
    print(f"peak table -> {os.path.join(args.folder, 'peaks.csv')}")


def cmd_demo(args):
    from .synth import pp_series, pp_peaks
    from .model import XRDPeakModel
    from .series import fit_series
    x, Y, truth = pp_series(n=args.n)
    m = XRDPeakModel(pp_peaks(), x_min=4.0, x_max=26.0)
    _, results = fit_series(x, Y, m, fix_amorphous_shape=True)
    c = np.array([r.crystallinity for r in results])
    print(f"synthetic series of {len(Y)}: |fit - truth| mean {np.mean(np.abs(c - truth)):.4f}, "
          f"max {np.max(np.abs(c - truth)):.4f}; {np.mean([r.seconds for r in results]):.3f} s per profile")


def build_parser(prog="empeaks xrd"):
    ap = argparse.ArgumentParser(prog=prog, description="XRD profile fitting and crystallinity (EMPeaks.XRD)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--x-min", type=float, default=4.0, help="window start (deg, default 4)")
        p.add_argument("--x-max", type=float, default=26.0, help="window end (deg, default 26)")
        p.add_argument("--weights", choices=["poisson", "none"], default="poisson")

    p = sub.add_parser("suggest", help="suggest crystalline peaks -> peak table CSV")
    p.add_argument("data", help="one profile, or a glob such as 'profiles/*.txt' (uses the mean)")
    p.add_argument("-n", type=int, default=13)
    p.add_argument("-o", "--output", default="peaks.csv")
    common(p)
    p.set_defaults(func=cmd_suggest)

    p = sub.add_parser("fit", help="fit one profile")
    p.add_argument("data")
    p.add_argument("--peaks", required=True, help="peak table (CSV or JSON)")
    p.add_argument("--em-iter", type=int, default=80)
    p.add_argument("--plot", help="save a figure (PNG)")
    p.add_argument("--json", help="save the result (JSON)")
    common(p)
    p.set_defaults(func=cmd_fit)

    p = sub.add_parser("series", help="fit many profiles -> CSV")
    p.add_argument("data", help="glob, e.g. 'profile2/lscan_*_2th.txt'")
    p.add_argument("--peaks", required=True)
    p.add_argument("-o", "--output", default="results.csv")
    p.add_argument("--plot", help="save crystallinity vs index (PNG)")
    p.add_argument("--fix-amorphous-shape", action="store_true",
                   help="keep amorphous peak position/width/shape from the mean profile")
    p.add_argument("--no-guard", action="store_true", help="skip the refit from the reference")
    p.add_argument("--limit", type=int, default=0, help="only the first N profiles")
    p.add_argument("--min-total", type=float, default=0.3,
                   help="skip profiles whose total intensity is below this fraction of the median (default 0.3)")
    common(p)
    p.set_defaults(func=cmd_series)

    p = sub.add_parser("example", help="write synthetic PP-like profiles and a peak table to a folder")
    p.add_argument("folder", nargs="?", default="xrd-example")
    p.add_argument("-n", type=int, default=50)
    p.add_argument("--seed", type=int, default=0)
    p.set_defaults(func=cmd_example)

    p = sub.add_parser("demo", help="run on synthetic PP-like data and compare with the truth")
    p.add_argument("-n", type=int, default=40)
    p.set_defaults(func=cmd_demo)
    return ap


def main(argv=None, prog="empeaks xrd"):
    args = build_parser(prog).parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main(prog="python -m EMPeaks.XRD.cli")
