---
title: "Installation (Windows / macOS / Linux)"
description: "How to install EMPeaks-XRD from a wheel with uv on Windows, macOS, and Linux, use it in Jupyter, update it, and install it from source."
---

# 1. Setup (installation)

This page shows how to install EMPeaks-XRD on your PC so that the `empeaks` command works. It takes about 5–10 minutes.

::: info Before you start
- On Windows 10 / 11, use PowerShell. On Linux / macOS, use a terminal. Where the steps differ, switch with the tabs.
- You do not need to install Python separately. **uv** fetches a suitable Python version (3.11 or later).
- Do not install it into an environment that already has upstream EMPeaks (`empeaks`). The import name (`EMPeaks`) is the same, so they conflict. Create a new environment for it.
:::

## 1. Install uv

**uv** is a tool that manages Python itself and its libraries together.

::::tabs key:os
== Windows

```powershell
winget install --id astral-sh.uv -e
```

When it finishes, **close PowerShell and open it again**.

== Linux / macOS

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
::::

Check it. If a version number appears, it is working.

```powershell
uv --version
```

## 2. Download the wheel

The computational core of EMPeaks is written in Rust, so you install a file built for each OS (a **wheel**, `.whl`).

From the latest version on the [releases page](https://github.com/matumot/EMPeaks-XRD/releases), download the file for your OS.

| OS | File name |
|---|---|
| Windows (64-bit) | `empeaks_xrd-<version>-cp311-abi3-win_amd64.whl` |
| macOS (Intel and Apple silicon) | `empeaks_xrd-<version>-cp311-abi3-macosx_*_universal2.whl` |
| Linux (x86_64) | `empeaks_xrd-<version>-cp311-abi3-manylinux_*_x86_64.whl` |

## 3. Install into a working folder

Here we assume you have put the downloaded wheel in a working folder.

::::tabs key:os
== Windows

```powershell
mkdir C:\empeaks-work
```

```powershell
Set-Location C:\empeaks-work
```

```powershell
uv venv --python 3.12
```

```powershell
uv pip install (Get-ChildItem empeaks_xrd-*.whl).FullName
```

== Linux / macOS

```bash
mkdir -p ~/empeaks-work && cd ~/empeaks-work
uv venv --python 3.12
uv pip install ./empeaks_xrd-*.whl
```
::::

Check it. If a list of usage options appears, it is working.

```powershell
uv run empeaks xrd --help
```

::: tip Activate the virtual environment
Instead of adding `uv run` every time, you can activate the virtual environment. On Windows, use `.venv\Scripts\activate`. On Linux / macOS, use `source .venv/bin/activate`. This manual assumes it is active and writes `empeaks ...`.
:::

::: warning Folder location
On Windows, it is safest to put the virtual environment in a folder without Japanese characters or spaces (e.g., `C:\empeaks-work`). A virtual environment inside a cloud folder such as Google Drive can become very slow. Your data can stay in the cloud.
:::

## 4. Using it from Jupyter

```powershell
uv pip install jupyterlab
```

```powershell
uv run jupyter lab
```

## Updating to a new version

Download the new wheel from the releases page and install it again.

```powershell
uv pip install --reinstall (Get-ChildItem empeaks_xrd-*.whl | Sort-Object Name | Select-Object -Last 1).FullName
```

## Installing from source

Building from source requires the Rust toolchain. For details, see [15. For developers](./development).
