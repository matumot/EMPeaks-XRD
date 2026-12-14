# EMPeaks.XRD -- XRD extension of EMPeaks (unofficial)
# License: BSD-3-clause (see LICENSE at the repository root)
"""XRD crystallinity screen for EMPeaks Deck (added by the EMPeaks-XRD fork).

Steps: 1. data  ->  2. peak table  ->  3. fit one profile  ->  4. fit all.
"""
from __future__ import annotations

import io
import time
import zipfile

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from EMPeaks.XRD import XRDPeakModel, PeakSpec, suggest_peaks, fit_series, CRYSTAL, AMORPHOUS  # noqa: E402
from EMPeaks.XRD.profiles import pseudo_voigt  # noqa: E402

MANUAL = "https://matumot.github.io/EMPeaks-XRD/"

S = {
    "en": {
        "mode": "Analysis", "mode_spec": "Spectrum (EMPeaks)", "mode_xrd": "XRD crystallinity",
        "title": "XRD crystallinity (EMPeaks.XRD)",
        "intro": "Fit XRD profiles with constrained pseudo-Voigt peaks and get the crystallinity. Manual: ",
        "data": "XRD data", "upload": "Profiles (2 columns: 2θ, intensity; several files or one ZIP)",
        "synth": "Try with synthetic data (50 profiles)",
        "xmin": "2θ min (deg)", "xmax": "2θ max (deg)", "weights": "Weights",
        "t1": "1. Data", "t2": "2. Peak table", "t3": "3. Fit one profile", "t4": "4. Fit all",
        "nodata": "Upload profiles in the sidebar, or press “Try with synthetic data”.",
        "grid_err": "2θ grid differs between files: ", "read_err": "Could not read: ",
        "n_prof": "profiles", "points": "points", "mean": "mean of all profiles",
        "suggest": "Suggest crystalline peaks from the mean profile", "n_peaks": "Number of crystalline peaks",
        "add_am": "Add an amorphous peak", "load": "Load a peak table (CSV)",
        "edit_help": "Edit the table directly. kind = crystal or amorphous. Set min = max to fix a parameter. "
                     "Add or delete rows with the table's own controls.",
        "download_peaks": "Download peak table (CSV)", "nopeaks": "Make a peak table first (tab 2).",
        "peak_err": "Peak table problem: ",
        "profile": "Profile", "fit": "Fit", "cryst": "Crystallinity",
        "results": "Fitted peaks",
        "fix_am": "Fix amorphous shape (position, width, η) to the mean-profile fit",
        "guard": "Guard against local minima (refit from the reference when better)",
        "min_total": "Skip profiles with total intensity below this fraction of the median",
        "limit": "Only the first N profiles (0 = all)", "run": "Fit all profiles",
        "done": "Done", "per": "s per profile", "skipped": "skipped",
        "download_res": "Download results (CSV)", "show": "Show the fit of profile",
        "truth": "truth (synthetic)", "steps": "Largest step between neighbours",
    },
    "ja": {
        "mode": "解析の種類", "mode_spec": "スペクトル（EMPeaks）", "mode_xrd": "XRD の結晶化度",
        "title": "XRD の結晶化度（EMPeaks.XRD）",
        "intro": "範囲つきの疑フォークト関数で XRD プロファイルをフィットし、結晶化度を求めます。マニュアル：",
        "data": "XRD データ", "upload": "プロファイル（2θ と強度の 2 列。複数のファイルか ZIP 1 つ）",
        "synth": "合成データで試す（50 本）",
        "xmin": "2θ の下限（度）", "xmax": "2θ の上限（度）", "weights": "重み",
        "t1": "1. データ", "t2": "2. ピーク表", "t3": "3. 1 本をフィット", "t4": "4. まとめて処理",
        "nodata": "左の欄でプロファイルを読みこむか、「合成データで試す」を押してください。",
        "grid_err": "ファイルによって 2θ の刻みが違います：", "read_err": "読めませんでした：",
        "n_prof": "本", "points": "点", "mean": "全プロファイルの平均",
        "suggest": "平均プロファイルから結晶性ピークの候補を出す", "n_peaks": "結晶性ピークの数",
        "add_am": "非晶性ピークを 1 本足す", "load": "ピーク表（CSV）を読みこむ",
        "edit_help": "表を直接書きかえられます。kind は crystal（結晶性）か amorphous（非晶性）。"
                     "min と max を同じ値にすると固定。行の追加・削除は表の機能でできます。",
        "download_peaks": "ピーク表をダウンロード（CSV）", "nopeaks": "先にピーク表を作ってください（タブ 2）。",
        "peak_err": "ピーク表に問題があります：",
        "profile": "プロファイル", "fit": "フィット", "cryst": "結晶化度",
        "results": "フィットしたピーク",
        "fix_am": "非晶性ピークの形（位置・幅・η）を平均プロファイルの結果に固定する",
        "guard": "局所解の見張り（基準から始めたほうが良ければ置き換える）",
        "min_total": "強度の合計が中央値のこの割合より小さいプロファイルを飛ばす",
        "limit": "はじめの N 本だけ（0 = すべて）", "run": "すべてのプロファイルをフィット",
        "done": "完了", "per": "秒／本", "skipped": "本を飛ばしました",
        "download_res": "結果をダウンロード（CSV）", "show": "フィットを見るプロファイル",
        "truth": "正解（合成データ）", "steps": "隣どうしの差の最大",
    },
}

COLUMNS = ["name", "kind", "center", "center_min", "center_max", "fwhm", "fwhm_min", "fwhm_max",
           "eta", "eta_min", "eta_max"]


def _t(key):
    return S.get(st.session_state.get("lang", "en"), S["en"]).get(key, key)


def _w(widget, store, label_key, default, *args, where=st, **kw):
    """A widget whose value survives a language switch.

    Streamlit treats a widget with a new (translated) label as a new widget, so
    the value is kept in ``st.session_state[store]`` and the widget key carries
    the language.
    """
    ss = st.session_state
    ss.setdefault(store, default)
    key = f"{store}__w_{ss.get('lang', 'en')}_{ss.get(store + '__v', 0)}"
    fn = getattr(where, widget)
    if widget in ("radio", "selectbox"):
        options = kw.pop("options")
        val = ss[store] if ss[store] in options else options[0]
        out = fn(_t(label_key), options, index=options.index(val), key=key, **kw)
    else:
        out = fn(_t(label_key), *args, value=ss[store], key=key, **kw)
    ss[store] = out
    return out


def _set(store, value):
    """Set a value kept by :func:`_w` from code (drops the widgets' own state)."""
    st.session_state[store] = value
    st.session_state[store + "__v"] = st.session_state.get(store + "__v", 0) + 1  # new widget key


# --------------------------------------------------------------------- mode
def xrd_mode_selected() -> bool:
    """Sidebar switch between the upstream spectrum screen and the XRD screen."""
    choice = _w("radio", "xrd_mode", "mode", "spec", where=st.sidebar, options=["spec", "xrd"],
                format_func=lambda k: _t("mode_" + k))
    return choice == "xrd"


# ----------------------------------------------------------------- data I/O
def _parse_text(raw: bytes):
    text = raw.decode("utf-8", errors="replace").replace(",", " ")
    a = np.loadtxt(io.StringIO(text), comments="#")
    return a[:, 0], a[:, 1]


def _read_uploads(files):
    items = []
    for f in files:
        data = f.getvalue()
        if f.name.lower().endswith(".zip"):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for n in z.namelist():
                    if n.endswith("/") or "__MACOSX" in n:
                        continue
                    items.append((n.rsplit("/", 1)[-1], z.read(n)))
        else:
            items.append((f.name, data))
    items.sort(key=lambda kv: kv[0])
    names, rows, x0 = [], [], None
    for name, raw in items:
        try:
            x, y = _parse_text(raw)
        except Exception:  # noqa: BLE001
            st.warning(_t("read_err") + name)
            continue
        if x0 is None:
            x0 = x
        elif x.shape != x0.shape or not np.allclose(x, x0):
            st.error(_t("grid_err") + name)
            return None
        names.append(name.rsplit(".", 1)[0])
        rows.append(y)
    if not rows:
        return None
    return names, x0, np.array(rows)


def _peaks_to_df(peaks):
    return pd.DataFrame([{
        "name": p.name, "kind": p.kind, "center": p.center,
        "center_min": p.center_range[0], "center_max": p.center_range[1],
        "fwhm": p.fwhm, "fwhm_min": p.fwhm_range[0], "fwhm_max": p.fwhm_range[1],
        "eta": p.eta, "eta_min": p.eta_range[0], "eta_max": p.eta_range[1]} for p in peaks], columns=COLUMNS)


def _df_to_peaks(df):
    peaks = []
    for i, r in df.reset_index(drop=True).iterrows():
        if pd.isna(r.get("center")) or pd.isna(r.get("fwhm")):
            continue
        g = lambda k, d: float(r[k]) if k in r and not pd.isna(r[k]) else d  # noqa: E731
        c, w = float(r["center"]), float(r["fwhm"])
        kind = str(r.get("kind") or CRYSTAL).strip() or CRYSTAL
        if kind not in (CRYSTAL, AMORPHOUS):
            raise ValueError(f"row {i + 1}: kind must be 'crystal' or 'amorphous'")
        peaks.append(PeakSpec(
            center=c, fwhm=w, kind=kind, name=str(r.get("name") or f"p{i + 1:02d}"),
            center_range=(g("center_min", c - 0.2), g("center_max", c + 0.2)),
            fwhm_range=(g("fwhm_min", 0.1), g("fwhm_max", 1.5)),
            eta=g("eta", 0.5), eta_range=(g("eta_min", 0.0), g("eta_max", 1.0))))
    return peaks


def _set_peaks(df):
    """Replace the peak table (and reset the editor)."""
    st.session_state["xrd_peaks"] = df.reset_index(drop=True)
    st.session_state["xrd_peaks_ver"] = st.session_state.get("xrd_peaks_ver", 0) + 1


def _model():
    peaks = _df_to_peaks(st.session_state.get("xrd_peaks_current", st.session_state["xrd_peaks"]))
    if not peaks:
        raise ValueError("no peaks")
    return XRDPeakModel(peaks, x_min=st.session_state["xrd_xmin"], x_max=st.session_state["xrd_xmax"],
                        weights=st.session_state["xrd_weights"])


def _model_from_result(res):
    m = _model()
    for p, q in zip(m.peaks, res.peaks):
        p.area, p.center, p.fwhm, p.eta = q["area"], q["center"], q["fwhm"], q["eta"]
    m.bg_left, m.bg_right = res.background["left"], res.background["right"]
    return m


# -------------------------------------------------------------------- plots
def _fit_figure(x, y, m, title):
    fig, (ax, axr) = plt.subplots(2, 1, figsize=(9, 5), sharex=True, gridspec_kw={"height_ratios": [3, 1]})
    w = (x >= m.x_min) & (x <= m.x_max)
    xs = np.linspace(m.x_min, m.x_max, 1500)
    comp = m.components(xs)
    bg = comp[-1] if m.background == "linear" else np.zeros_like(xs)
    amor = sum((comp[i] for i, p in enumerate(m.peaks) if p.kind == AMORPHOUS), np.zeros_like(xs))
    ax.plot(x[w], y[w], ".", ms=3, color="k", label="data")
    ax.fill_between(xs, 0, bg, color="0.75", label="background")
    ax.fill_between(xs, bg, bg + amor, color="tab:orange", alpha=0.4, label="amorphous")
    ax.fill_between(xs, bg + amor, m.predict(xs), color="tab:blue", alpha=0.35, label="crystalline")
    for p in m.peaks:
        if p.kind == CRYSTAL:
            ax.plot(xs, bg + amor + p.area * pseudo_voigt(xs, p.center, p.fwhm, p.eta), lw=0.5, color="tab:blue")
    ax.plot(xs, m.predict(xs), color="tab:red", lw=1.2, label="fit")
    ax.set_ylabel("intensity")
    ax.set_title(title)
    ax.legend(fontsize=8)
    axr.plot(x[w], y[w] - m.predict(x[w]), ".", ms=2, color="k")
    axr.axhline(0, color="tab:red", lw=0.8)
    axr.set_xlabel("2θ (deg)")
    axr.set_ylabel("residual")
    fig.tight_layout()
    return fig


def _result_table(res):
    return pd.DataFrame([{"name": q["name"], "kind": q["kind"], "center": round(q["center"], 4),
                          "fwhm": round(q["fwhm"], 4), "eta": round(q["eta"], 3), "area": round(q["area"], 3)}
                         for q in res.peaks])


# --------------------------------------------------------------------- board
def xrd_board():
    ss = st.session_state
    ss.setdefault("xrd_peaks", pd.DataFrame(columns=COLUMNS))

    # ---- sidebar
    st.sidebar.header(_t("data"))
    files = st.sidebar.file_uploader(_t("upload"), accept_multiple_files=True,
                                     type=["txt", "dat", "xy", "csv", "zip"], key="xrd_files")
    if st.sidebar.button(_t("synth")):
        from EMPeaks.XRD.synth import pp_series, pp_peaks
        x, Y, truth = pp_series(n=50)
        ss["xrd_data"] = ([f"synth_{i:04d}" for i in range(1, 51)], x, Y)
        ss["xrd_truth"] = truth
        _set_peaks(_peaks_to_df(pp_peaks()))
        _set("xrd_xmin", 4.0)
        _set("xrd_xmax", 26.0)
        ss.pop("xrd_series", None)
    elif files:
        key = tuple((f.name, f.size) for f in files)
        if ss.get("xrd_files_key") != key:
            data = _read_uploads(files)
            if data is not None:
                ss["xrd_data"], ss["xrd_files_key"] = data, key
                _set("xrd_xmin", float(data[1].min()))
                _set("xrd_xmax", float(data[1].max()))
                ss.pop("xrd_truth", None)
                ss.pop("xrd_series", None)
    data = ss.get("xrd_data")
    lo, hi = (float(data[1].min()), float(data[1].max())) if data else (0.0, 90.0)
    _w("number_input", "xrd_xmin", "xmin", lo, where=st.sidebar, step=0.5, format="%.2f")
    _w("number_input", "xrd_xmax", "xmax", hi, where=st.sidebar, step=0.5, format="%.2f")
    _w("selectbox", "xrd_weights", "weights", "poisson", where=st.sidebar, options=["poisson", "none"])

    # ---- main
    st.header(_t("title"))
    st.caption(_t("intro") + MANUAL)
    if not data:
        st.info(_t("nodata"))
        return
    names, x, Y = data
    tab1, tab2, tab3, tab4 = st.tabs([_t("t1"), _t("t2"), _t("t3"), _t("t4")])

    with tab1:
        st.write(f"{len(Y)} {_t('n_prof')} · {len(x)} {_t('points')} · 2θ {x[0]:.2f}–{x[-1]:.2f}°")
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.6))
        a1.imshow(np.log10(np.clip(Y, 1, None)).T, aspect="auto", origin="lower",
                  extent=[1, len(Y), x[0], x[-1]], cmap="viridis")
        a1.axhline(ss["xrd_xmin"], color="w", lw=0.8, ls="--")
        a1.axhline(ss["xrd_xmax"], color="w", lw=0.8, ls="--")
        a1.set_xlabel("profile"); a1.set_ylabel("2θ (deg)"); a1.set_title("log10 intensity")
        a2.plot(x, Y.mean(0), color="k", lw=1)
        a2.axvspan(ss["xrd_xmin"], ss["xrd_xmax"], color="tab:blue", alpha=0.08)
        a2.set_xlabel("2θ (deg)"); a2.set_title("mean profile")
        fig.tight_layout(); st.pyplot(fig); plt.close(fig)

    with tab2:
        c1, c2, c3 = st.columns([2, 1, 1])
        n = _w("number_input", "xrd_npeaks", "n_peaks", 13, where=c2, min_value=1, max_value=40)
        if c1.button(_t("suggest")):
            cr = suggest_peaks(x, Y.mean(0), n=int(n), x_min=ss["xrd_xmin"], x_max=ss["xrd_xmax"])
            old = ss.get("xrd_peaks_current", ss["xrd_peaks"])
            keep = old[old["kind"] == AMORPHOUS] if len(old) else old
            _set_peaks(pd.concat([_peaks_to_df(cr), keep], ignore_index=True))
        if c3.button(_t("add_am")):
            mid = 0.5 * (ss["xrd_xmin"] + ss["xrd_xmax"])
            span = ss["xrd_xmax"] - ss["xrd_xmin"]
            cur = ss.get("xrd_peaks_current", ss["xrd_peaks"])
            k = int((cur["kind"] == AMORPHOUS).sum()) + 1 if len(cur) else 1
            row = _peaks_to_df([PeakSpec(center=mid, fwhm=span / 4, kind=AMORPHOUS, name=f"am{k}",
                                         center_range=(ss["xrd_xmin"], ss["xrd_xmax"]),
                                         fwhm_range=(span / 20, span))])
            _set_peaks(pd.concat([cur, row], ignore_index=True))
        up = st.file_uploader(_t("load"), type=["csv"], key="xrd_peak_file")
        if up is not None and ss.get("xrd_peak_file_key") != (up.name, up.size):
            df = pd.read_csv(up)
            for col in COLUMNS:
                if col not in df:
                    df[col] = np.nan
            _set_peaks(df[COLUMNS])
            ss["xrd_peak_file_key"] = (up.name, up.size)
        st.caption(_t("edit_help"))
        edited = st.data_editor(
            ss["xrd_peaks"], num_rows="dynamic", use_container_width=True, key=f"xrd_peak_editor_{ss.get('xrd_peaks_ver', 0)}",
            column_config={"kind": st.column_config.SelectboxColumn("kind", options=[CRYSTAL, AMORPHOUS])})
        st.download_button(_t("download_peaks"), edited.to_csv(index=False).encode("utf-8"),
                           "peaks.csv", "text/csv")
        ss["xrd_peaks_current"] = edited

    peaks_df = ss.get("xrd_peaks_current", ss["xrd_peaks"])

    with tab3:
        if not len(peaks_df):
            st.info(_t("nopeaks"))
        else:
            choice = _w("selectbox", "xrd_pick", "profile", "__mean__", options=["__mean__"] + names,
                        format_func=lambda k: _t("mean") if k == "__mean__" else k)
            y = Y.mean(0) if choice == "__mean__" else Y[names.index(choice)]
            if st.button(_t("fit"), key="xrd_fit_one"):
                try:
                    m = _model()
                    t0 = time.perf_counter()
                    res = m.fit(x, y, em_iter=80)
                    res.seconds = time.perf_counter() - t0
                    ss["xrd_one"] = (choice, m, res)
                except Exception as e:  # noqa: BLE001
                    st.error(_t("peak_err") + str(e))
            if ss.get("xrd_one") and ss["xrd_one"][0] == choice:
                _, m, res = ss["xrd_one"]
                k1, k2, k3 = st.columns(3)
                k1.metric(_t("cryst"), f"{res.crystallinity:.4f}")
                k2.metric("Rwp", f"{res.r_wp:.4f}")
                k3.metric("time", f"{res.seconds:.2f} s")
                fig = _fit_figure(x, y, m, f"{'mean profile' if choice == '__mean__' else choice}: crystallinity {res.crystallinity:.4f}")
                st.pyplot(fig); plt.close(fig)
                st.subheader(_t("results"))
                st.dataframe(_result_table(res), use_container_width=True)

    with tab4:
        if not len(peaks_df):
            st.info(_t("nopeaks"))
            return
        fix = _w("checkbox", "xrd_fix", "fix_am", True)
        guard = _w("checkbox", "xrd_guard", "guard", True)
        c1, c2 = st.columns(2)
        min_total = _w("number_input", "xrd_mintotal", "min_total", 0.3, where=c1, min_value=0.0, max_value=1.0, step=0.05)
        limit = _w("number_input", "xrd_limit", "limit", 0, where=c2, min_value=0, max_value=len(Y))
        if st.button(_t("run"), type="primary"):
            try:
                m = _model()
            except Exception as e:  # noqa: BLE001
                st.error(_t("peak_err") + str(e))
                return
            sel = slice(0, int(limit) if limit else len(Y))
            bar = st.progress(0.0)
            t0 = time.perf_counter()

            def prog(i, nall, res):
                bar.progress((i + 1) / nall, text=f"{i + 1}/{nall}  {names[sel][i]}  {res.crystallinity:.4f}")

            _, results = fit_series(x, Y[sel], m, names=names[sel], guard=guard, fix_amorphous_shape=fix,
                                    min_total_fraction=float(min_total), progress=prog)
            ss["xrd_series"] = (names[sel], results, time.perf_counter() - t0)
        if ss.get("xrd_series"):
            nm, results, secs = ss["xrd_series"]
            c = np.array([r.crystallinity for r in results])
            ok = np.isfinite(c)
            st.success(f"{_t('done')}: {secs:.1f} s ({secs / max(len(results), 1):.2f} {_t('per')}), "
                       f"{(~ok).sum()} {_t('skipped')}")
            fig, ax = plt.subplots(figsize=(10, 3.4))
            ix = np.arange(1, len(c) + 1)
            ax.plot(ix[ok], c[ok], ".", ms=4, label="fit")
            if ss.get("xrd_truth") is not None:
                ax.plot(ix, ss["xrd_truth"][: len(c)], "-", color="k", lw=1, label="truth (synthetic)")
            ax.set_xlabel("profile"); ax.set_ylabel("crystallinity"); ax.legend(fontsize=8)
            fig.tight_layout(); st.pyplot(fig); plt.close(fig)
            if ok.sum() > 1:
                st.write(f"{_t('steps')}: {np.nanmax(np.abs(np.diff(np.where(ok, c, np.nan)))):.4f}")
            rows = []
            for n_, r in zip(nm, results):
                row = {"name": n_}
                row.update(r.to_row())
                rows.append(row)
            df = pd.DataFrame(rows)
            st.dataframe(df[["name", "crystallinity", "r_wp", "success", "seconds"]], use_container_width=True,
                         height=240)
            st.download_button(_t("download_res"), df.to_csv(index=False).encode("utf-8"), "results.csv", "text/csv")
            pick = _w("selectbox", "xrd_series_pick", "show", None,
                      options=[n_ for n_, r in zip(nm, results) if np.isfinite(r.crystallinity)])
            if pick:
                i = nm.index(pick)
                fig = _fit_figure(x, Y[names.index(pick)], _model_from_result(results[i]),
                                  f"{pick}: crystallinity {results[i].crystallinity:.4f}")
                st.pyplot(fig); plt.close(fig)
