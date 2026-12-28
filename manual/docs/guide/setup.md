---
title: "インストール（Windows / macOS / Linux）"
description: "EMPeaks-XRD を uv とホイールで Windows、macOS、Linux に入れる手順。Jupyter で使う方法、新しい版への更新、ソースからのインストールも説明します。"
---

# 1. 準備（インストール）

このページでは、EMPeaks-XRD を手元の PC に入れて、コマンド `empeaks` が使えるようにします。所要時間は 5〜10 分ほどです。

::: info このページの前提
- Windows 10 / 11 では PowerShell、Linux / macOS ではターミナルを使います。手順がちがうところはタブで切り替えます。
- Python を別に入れる必要はありません。**uv** が必要な版（3.11 以上）の Python を取ってきます。
- 本家の EMPeaks（`empeaks`）を入れている環境には入れないでください。読み込む名前（`EMPeaks`）が同じなので、ぶつかります。新しい環境を作って入れます。
:::

## 1. uv を入れる

**uv** は、Python 本体とライブラリをまとめて管理する道具です。

::::tabs key:os
== Windows

```powershell
winget install --id astral-sh.uv -e
```

入れ終わったら、**PowerShell をいったん閉じて、開きなおします**。

== Linux / macOS

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
::::

確かめます。版の番号が出れば大丈夫です。

```powershell
uv --version
```

## 2. ホイールを取ってくる

EMPeaks の計算の中心は Rust で書かれているので、OS ごとにビルドしたファイル（**ホイール**、`.whl`）を入れます。

[リリースのページ](https://github.com/matumot/EMPeaks-XRD/releases) の最新の版から、自分の OS のものを取ってきます。

| OS | ファイル名 |
|---|---|
| Windows（64 ビット） | `empeaks_xrd-<版>-cp311-abi3-win_amd64.whl` |
| macOS（Intel と Apple シリコン） | `empeaks_xrd-<版>-cp311-abi3-macosx_*_universal2.whl` |
| Linux（x86_64） | `empeaks_xrd-<版>-cp311-abi3-manylinux_*_x86_64.whl` |

## 3. 作業フォルダに入れる

ここでは、取ってきたホイールを作業フォルダに置いたとして進めます。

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

確かめます。使い方の一覧が出れば大丈夫です。

```powershell
uv run empeaks xrd --help
```

::: tip 仮想環境に入る
毎回 `uv run` を付ける代わりに、仮想環境に入っておくこともできます。Windows は `.venv\Scripts\activate`、Linux / macOS は `source .venv/bin/activate` です。このマニュアルでは、入っている前提で `empeaks ...` と書きます。
:::

::: warning フォルダの場所
Windows では、日本語や空白を含まないフォルダ（例：`C:\empeaks-work`）に仮想環境を置くと安全です。Google ドライブなどのクラウドのフォルダの中に仮想環境を置くと、とても遅くなることがあります。データはクラウドにあっても構いません。
:::

## 4. Jupyter で使うとき

```powershell
uv pip install jupyterlab
```

```powershell
uv run jupyter lab
```

## 新しい版にする

リリースのページから新しいホイールを取ってきて、もう一度入れます。

```powershell
uv pip install --reinstall (Get-ChildItem empeaks_xrd-*.whl | Sort-Object Name | Select-Object -Last 1).FullName
```

## ソースから入れる

ソースからビルドするには、Rust のツールチェーンが必要です。くわしくは [15. 開発する人へ](./development) を見てください。
