---
title: "開発する人へ：ビルドとリリース"
description: "EMPeaks-XRD のリポジトリの構成、Rust を含むビルド、リリース、本家の更新の取りこみ、マニュアルの編集方法を説明します。"
---

# 15. 開発する人へ

## リポジトリのつくり

| 場所 | 中身 |
|---|---|
| `EMPeaks/` | 本家のパッケージ（GMM などのモデル、背景、EM の中心） |
| `EMPeaks/_rust_core/` | 本家の Rust の計算部分 |
| `EMPeaks/XRD/` | **このフォークで足した XRD 拡張** |
| `cli/main.py` | コマンド `empeaks`。このフォークで `empeaks xrd ...` の入口を足した |
| `gui/` | 本家の GUI（Streamlit） |
| `tests/xrd/` | XRD 拡張のテスト |
| `manual/` | このマニュアル（VitePress） |
| `.github/workflows/` | ホイールのビルドとリリース、マニュアルの公開 |

本家との差を小さく保つため、本家のファイルへの変更は `cli/main.py`、`pyproject.toml`、`.gitignore`、`README.md` だけにしています。

## Rust なしで試す

XRD 拡張と、本家の Python の計算は、Rust なしでも動きます。リポジトリを `PYTHONPATH` に入れて使います。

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

## Rust ごとビルドする

Rust のツールチェーン（<https://rustup.rs/>）と、Windows では Visual Studio Build Tools（C++）が必要です。

```powershell
uv pip install maturin
```

```powershell
uv run maturin develop --release
```

## リリース

1. `pyproject.toml` の `version` を上げます（例：`3.0.0+xrd.2`）。本家の新しい版を取りこんだときは、`+` の前も本家の版にそろえます（例：`3.1.0+xrd.1`）。
2. タグを付けて push します。

```powershell
git tag v3.0.0+xrd.2
```

```powershell
git push origin v3.0.0+xrd.2
```

GitHub Actions（`.github/workflows/release.yml`）が、XRD のテストのあと、Windows・macOS・Linux のホイールを作り、リリースに載せます。

## 本家の更新を取りこむ

```powershell
git fetch upstream
```

```powershell
git merge upstream/master
```

ぶつかりやすいのは `cli/main.py` と `pyproject.toml` です。

## マニュアル

```powershell
Set-Location manual
```

```powershell
npm install
```

```powershell
npm run dev
```

`http://localhost:5173/` で見られます。`xrd` ブランチの `manual/` を push すると、GitHub Actions（`.github/workflows/manual.yml`）が GitHub Pages に公開します。図は合成データから作ります。

```powershell
uv run --no-project python manual/scripts/make_figures.py manual/docs/public/img
```

```powershell
uv run --no-project python manual/scripts/make_core_figures.py manual/docs/public/img
```
