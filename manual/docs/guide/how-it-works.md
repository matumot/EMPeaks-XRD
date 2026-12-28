---
title: "XRD の結晶化度の計算のしくみ：疑フォークトフィットと EM"
description: "EMPeaks-XRD の計算方法。疑フォークト関数と一次関数の背景によるモデル、スペクトル適応 EM と範囲つき最小二乗の 2 段階のフィット、結晶化度の定義を説明します。"
---

# 11. 計算のしくみ

## モデル

フィット範囲 $[x_\mathrm{min}, x_\mathrm{max}]$ の中の強度 $y(x)$ を、次の和で表します。

$$
\hat y(x) = \sum_{k} A_k\, \mathrm{PV}(x; c_k, w_k, \eta_k) + b(x)
$$

- $\mathrm{PV}$：面積 1 の疑フォークト関数（Origin の `PsdVoigt1` と同じ形）

$$
\mathrm{PV}(x; c, w, \eta) = \eta\, \frac{2}{\pi w}\,\frac{1}{1 + 4(x-c)^2/w^2} + (1-\eta)\, \frac{\sqrt{4\ln 2}}{\sqrt{\pi}\, w}\, e^{-4\ln 2\,(x-c)^2/w^2}
$$

- $A_k$：面積、$c_k$：位置、$w_k$：半値全幅、$\eta_k$：ローレンツ成分の割合
- $b(x)$：範囲の両端の高さ $b_\mathrm{L}, b_\mathrm{R} \ge 0$ を結ぶ直線（範囲の中で負にならない）

拘束は、$A_k \ge 0$ と、ピーク表に書いた $c_k, w_k, \eta_k$ の範囲です。

## 1 段目：スペクトル適応 EM（EMPeaks の考え方）

EMPeaks の論文（Matsumura et al., 2019）の考え方に沿って、強度を「各 2θ に落ちたカウントの数」とみなし、混合分布の最尤推定として解きます。

1. **E ステップ**：各点の強度を、いまの成分の値の比で、成分に分けます。
   $r_k(x) = A_k \mathrm{PV}_k(x) / \hat y(x)$
2. **M ステップ**：成分ごとに、自分に割り当てられた強度 $y(x)\,r_k(x)$ だけを見て、形（$c_k, w_k, \eta_k$）を最尤で更新し、面積を割り当ての合計から決めます。

成分ごとの小さな問題に分かれるので、局所解に落ちにくく、初期値が多少ずれていても安定に動きます。

EMPeaks との違いは M ステップです。EMPeaks の疑フォークトの M ステップは、位置と幅を方程式の根で求め、η を 0.8〜1.0 の格子で探します。ピークごとの範囲は扱えません。XRD 拡張では、M ステップを **範囲つきの最適化**（L-BFGS-B）にして、ピーク表の範囲を守らせています。

## 2 段目：範囲つき最小二乗

EM の結果から、すべてのパラメータをいっしょに、範囲つきの最小二乗（scipy の `least_squares`、trust region reflective 法）で仕上げます。

$$
\min \sum_i \left(\frac{\hat y(x_i) - y_i}{\sigma_i}\right)^2, \qquad \sigma_i = \sqrt{\max(y_i, 1)}\ \ (\texttt{weights="poisson"})
$$

`--weights none` にすると $\sigma_i = 1$（ふつうの最小二乗）になります。

## 結晶化度

フィット範囲の中の点について、曲線の値の和をとります。

$$
X_\mathrm{c} = \frac{\sum_i \hat y_\mathrm{cryst}(x_i)}{\sum_i \hat y_\mathrm{cryst}(x_i) + \sum_i \hat y_\mathrm{amor}(x_i)}
$$

$\hat y_\mathrm{amor}$ には、非晶性ピークと一次関数の背景が入ります。範囲の外に出た裾は数えません。刻みが一定なら、積分強度の比と同じです。

## まとめて処理するとき

[9. まとめて処理](./series) の「処理の流れ」のとおりです。基準（平均プロファイルの結果）は EM から、2 本目からは前の結果から最小二乗だけで求めます。

## 参考文献

- T. Matsumura, N. Nagamura, S. Akaho, K. Nagata, Y. Ando, "Spectrum adapted expectation-maximization algorithm for high-throughput peak shift analysis", *Sci. Technol. Adv. Mater.* **20**, 733 (2019). [doi:10.1080/14686996.2019.1620123](https://doi.org/10.1080/14686996.2019.1620123)
- T. Matsumura et al., *Sci. Technol. Adv. Mater.: Methods* **1**, 45 (2021). [doi:10.1080/27660400.2021.1899449](https://doi.org/10.1080/27660400.2021.1899449)
- T. Matsumura et al., *Sci. Technol. Adv. Mater.: Methods* **3**, 2159753 (2023)（背景のモデル）. [doi:10.1080/27660400.2022.2159753](https://doi.org/10.1080/27660400.2022.2159753)
- 永村直佳 ほか, 表面と真空 **64**, 382 (2021)（日本語の解説）.
