---
title: "ライセンス・引用・データの扱い"
description: "EMPeaks-XRD のライセンス（BSD-3-Clause）、本家 EMPeaks との関係、論文で使うときの引用、データの扱いについて説明します。"
---

# 14. ライセンス・引用・データの扱い

## ライセンス

EMPeaks-XRD は、EMPeaks と同じ **BSD-3-Clause** です。

- EMPeaks 本体の著作権表示（© 産業技術総合研究所、© 東京科学大 安東康伸）とライセンス文は、リポジトリ直下の `LICENSE` のまま残しています。
- このフォークで足したもの（`EMPeaks/XRD/`、`cli/main.py` の `xrd` の入口、マニュアル、ワークフロー）も、同じ BSD-3-Clause です。

## 非公式なフォークであること

- EMPeaks-XRD は、本家 [yasunobu-ando/EMPeaks](https://github.com/yasunobu-ando/EMPeaks) の **非公式なフォーク** です。本家の作者や所属機関が作ったり、保証・推奨したりしているものではありません。
- 本家と取り違えないように、配布名（`empeaks-xrd`）、リポジトリ名（`EMPeaks-XRD`）、版（`3.0.0+xrd.1` など）を本家と分けています。
- このフォークの不具合や質問は、本家ではなく、[このリポジトリの Issues](https://github.com/matumot/EMPeaks-XRD/issues) へお願いします。
- XRD 拡張が本家に取りこまれたときは、本家を使ってください。

## 引用

EMPeaks（このフォークを含む）を使った結果を発表するときは、本家の論文を引用してください。

- T. Matsumura, N. Nagamura, S. Akaho, K. Nagata, Y. Ando, *Sci. Technol. Adv. Mater.* **20**, 733 (2019). [doi:10.1080/14686996.2019.1620123](https://doi.org/10.1080/14686996.2019.1620123)
- T. Matsumura et al., *Sci. Technol. Adv. Mater.: Methods* **1**, 45 (2021). [doi:10.1080/27660400.2021.1899449](https://doi.org/10.1080/27660400.2021.1899449)
- 背景のモデルを使ったとき：*Sci. Technol. Adv. Mater.: Methods* **3**, 2159753 (2023). [doi:10.1080/27660400.2022.2159753](https://doi.org/10.1080/27660400.2022.2159753)
- 決定論的アニーリングを使ったとき：*Sci. Technol. Adv. Mater.: Methods* **4**, 2373046 (2024). [doi:10.1080/27660400.2024.2373046](https://doi.org/10.1080/27660400.2024.2373046)
- TSDC モデルを使ったとき：*Sci. Technol. Adv. Mater.: Methods* **5**, 2441102 (2025). [doi:10.1080/27660400.2024.2441102](https://doi.org/10.1080/27660400.2024.2441102)

XRD 拡張を使ったときは、上に加えて、このリポジトリ（URL と版）を書いてください。

## データの扱い

このマニュアルの図と例は、すべて合成データです（`EMPeaks.XRD.synth`、`manual/scripts/`）。

自分の測定データを Issues や例として載せるときは、データの持ち主（試料の提供者、課題の責任者）の了解をとってください。
