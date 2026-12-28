---
title: "For developers: build and release"
description: "The EMPeaks-XRD repository layout, building with Rust, releasing, merging upstream updates, and editing the manual."
---

# 15. For developers

## Repository layout

| Location | Contents |
|---|---|
| `EMPeaks/` | Upstream package (models such as GMM, background, EM core) |
| `EMPeaks/_rust_core/` | Upstream Rust computation code |
| `EMPeaks/XRD/` | **XRD extension added by this fork** |
| `cli/main.py` | The `empeaks` command. This fork added the `empeaks xrd ...` entry point |
| `gui/` | Upstream GUI (Streamlit) |
| `tests/xrd/` | Tests for the XRD extension |
| `manual/` | This manual (VitePress) |
| `.github/workflows/` | Wheel build and release, manual publishing |

To keep the difference from upstream small, changes to upstream files are limited to `cli/main.py`, `pyproject.toml`, `.gitignore`, and `README.md`.

## Try it without Rust

The XRD extension and the upstream Python computation work without Rust. Put the repository on `PYTHONPATH`.

```powershell
git clone -b xrd https://github.com/matumot/EMPeaks-XRD.git
```

```powershell
Set-Location EMPeaks-XRD
```

```powershell
uv venv --python 3.12
```

```powershell
uv pip install numpy scipy matplotlib pandas pytest
```

```powershell
$env:PYTHONPATH = (Get-Location).Path; $env:EMPEAKS_BACKEND = "python"
```

```powershell
uv run --no-project pytest -q tests/xrd
```

```powershell
uv run --no-project python -m EMPeaks.XRD.cli demo
```

## Build with Rust

You need the Rust toolchain (<https://rustup.rs/>). On Windows, you also need Visual Studio Build Tools (C++).

```powershell
uv pip install maturin
```

```powershell
uv run maturin develop --release
```

## Release

1. Bump `version` in `pyproject.toml` (for example, `3.0.0+xrd.2`). When you merge a new upstream version, also set the part before `+` to the upstream version (for example, `3.1.0+xrd.1`).
2. Create a tag and push it.

```powershell
git tag v3.0.0+xrd.2
```

```powershell
git push origin v3.0.0+xrd.2
```

GitHub Actions (`.github/workflows/release.yml`) runs the XRD tests, builds wheels for Windows, macOS, and Linux, and attaches them to the release.

## Merging upstream updates

```powershell
git fetch upstream
```

```powershell
git merge upstream/master
```

Conflicts are most likely in `cli/main.py` and `pyproject.toml`.

## Manual

```powershell
Set-Location manual
```

```powershell
npm install
```

```powershell
npm run dev
```

Open `http://localhost:5173/` to view it. When `manual/` on the `xrd` branch is pushed, GitHub Actions (`.github/workflows/manual.yml`) publishes it to GitHub Pages. The figures are made from synthetic data.

```powershell
uv run --no-project python manual/scripts/make_figures.py manual/docs/public/img
```

```powershell
uv run --no-project python manual/scripts/make_core_figures.py manual/docs/public/img
```
