EMPeaks-XRD (unofficial fork of EMPeaks)
========================

> [!IMPORTANT]
> This repository is an **unofficial fork** of [yasunobu-ando/EMPeaks](https://github.com/yasunobu-ando/EMPeaks).
> It is not made, maintained or endorsed by the EMPeaks authors (AIST / Science Tokyo).
> Please report problems of this fork here, not to the upstream repository.
>
> このリポジトリは [EMPeaks](https://github.com/yasunobu-ando/EMPeaks) の **非公式なフォーク** です。本家の作者・機関によるものではありません。
> このフォークの不具合や質問は、本家ではなくこのリポジトリの Issues へお願いします。

**Manual / マニュアル**

| | |
|---|---|
| 日本語 | https://matumot.github.io/EMPeaks-XRD/ |
| English | https://matumot.github.io/EMPeaks-XRD/en/ |

[English](#english) | [日本語](#日本語)

## English

### What this fork adds

EMPeaks (peak fitting by the spectrum-adapted EM algorithm) plus an XRD extension, **`EMPeaks.XRD`**:

* Pseudo-Voigt peaks with per-peak bounds on position, FWHM and Lorentzian fraction η, a linear background,
  and crystalline / amorphous peaks, giving the **crystallinity** of each profile.
* Batch fitting of long series (depth scans, time series): the mean profile is fitted first, each profile starts from
  the previous result, and a guard refits from the reference when that is better, so that the fit does not jump between local minima.
  Near-empty profiles are skipped. About 0.5 s per profile.
* Command `empeaks xrd {suggest, fit, series, example, demo}`, a Python API, and an XRD screen in the GUI
  (`empeaks deck`, then choose "XRD crystallinity").
* Everything in upstream EMPeaks 3.0.0 is included (Rust core, GUI `empeaks deck`).

### Quick start

1. Download the wheel for your OS from [Releases](https://github.com/matumot/EMPeaks-XRD/releases)
   (`empeaks_xrd-<version>-cp311-abi3-<platform>.whl`, Python 3.11 or later).
2. Install it with [uv](https://docs.astral.sh/uv/) in a new folder:

```
uv venv
uv pip install empeaks_xrd-<version>-cp311-abi3-<platform>.whl
```

3. Try it with synthetic data:

```
uv run empeaks xrd demo
uv run empeaks xrd example xrd-example
uv run empeaks xrd fit xrd-example/profiles/synth_0001.txt --peaks xrd-example/peaks.csv --plot fit.png
uv run empeaks xrd series "xrd-example/profiles/*.txt" --peaks xrd-example/peaks.csv -o results.csv --plot crystallinity.png
```

See the [manual](https://matumot.github.io/EMPeaks-XRD/en/) for peak tables, options and how it works.

### Notes

* Distribution name **`empeaks-xrd`**, version `<upstream version>+xrd.<n>` (e.g. `3.0.0+xrd.2`).
  The import name is still `EMPeaks`, so do not install it together with the upstream `empeaks` in one environment.
* License: BSD-3-Clause, as upstream. When you publish results, please cite the EMPeaks papers (see below and the manual).

## 日本語

### このフォークで足したもの

EMPeaks（スペクトル適応 EM アルゴリズムによるピーク分離）に、XRD 拡張 **`EMPeaks.XRD`** を足しました。

* ピークごとに位置・半値幅・ローレンツ成分の割合 η の範囲を決めた疑フォークト関数と一次関数の背景でフィットし、
  結晶性ピークと非晶性ピークに分けて、プロファイルごとの **結晶化度** を求めます。
* 深さ方向の走査や時間変化のような、たくさんのプロファイルをまとめてフィットします。平均プロファイルを基準にし、
  ひとつ前の結果から始め、基準から始めたほうが良ければ置き換える「見張り」で、局所解による飛びを防ぎます。
  強度がほとんどないプロファイルは飛ばします。1 本 0.5 秒ほどです。
* コマンド `empeaks xrd {suggest, fit, series, example, demo}`、Python から使う API、GUI の XRD 画面
  （`empeaks deck` で「XRD の結晶化度」を選ぶ）。
* 本家 EMPeaks 3.0.0 の機能（Rust の計算部分、GUI `empeaks deck`）はすべて入っています。

### すぐ試す

1. [Releases](https://github.com/matumot/EMPeaks-XRD/releases) から、自分の OS のホイールを取ってきます
   （`empeaks_xrd-<版>-cp311-abi3-<OS>.whl`、Python 3.11 以上）。
2. 新しいフォルダで、[uv](https://docs.astral.sh/uv/) を使って入れます。

```
uv venv
uv pip install empeaks_xrd-<版>-cp311-abi3-<OS>.whl
```

3. 合成データで動かしてみます。

```
uv run empeaks xrd demo
uv run empeaks xrd example xrd-example
uv run empeaks xrd fit xrd-example/profiles/synth_0001.txt --peaks xrd-example/peaks.csv --plot fit.png
uv run empeaks xrd series "xrd-example/profiles/*.txt" --peaks xrd-example/peaks.csv -o results.csv --plot crystallinity.png
```

ピーク表の作り方、オプション、計算のしくみは [マニュアル](https://matumot.github.io/EMPeaks-XRD/) を見てください。

### 注意

* 配布名は **`empeaks-xrd`**、版は `<本家の版>+xrd.<n>`（例：`3.0.0+xrd.2`）です。
  読みこむ名前は本家と同じ `EMPeaks` なので、本家の `empeaks` と同じ環境には入れないでください。
* ライセンスは本家と同じ BSD-3-Clause です。結果を発表するときは、EMPeaks の論文を引用してください（下の本家の README とマニュアルを参照）。

---

Everything below is the upstream README. / ここから下は本家の README です。

---

EMPeaks
========================

This package is for high-throughput peak analysis by using Spectrum Adapted EM algorithm.
Please refer the following paper when using this package:
[Sci. Tech. Adv. Mater. 20, 733-735 (2019).](https://www.tandfonline.com/doi/full/10.1080/14686996.2019.1620123);
[Sci. Tech. Adv. Mater. method 1, 45 (2021).](https://www.tandfonline.com/doi/abs/10.1080/27660400.2021.1899449)

## Version 3.0.x (Backend in Rust & GUI Application)
Version 3.0.x brings major updates to EMPeaks, focusing on performance and usability:
* **Backend in Rust**: The core algorithms have been rewritten in Rust, achieving substantial speedups in execution time and enabling more efficient high-throughput analysis.
* **GUI Application**: We have developed a new, user-friendly GUI application. It provides an intuitive environment for interactive data visualization, parameter tuning, and peak fitting.

### Installation

**1. Install via Wheel from GitHub Releases (Recommended for v3.0.x)**
We provide pre-compiled wheel (`.whl`) files for Python 3.11 and later. Download the appropriate `.whl` file for your operating system from the [GitHub Releases](https://github.com/yasunobu-ando/EMPeaks/releases) page. Then navigate to the downloaded directory in your terminal and install it using pip:

* **Windows (x64)**
  ```bash
  pip install empeaks-3.0.0-cp311-abi3-win_amd64.whl
  ```

* **macOS (Universal2 for Intel & Apple Silicon)**
  ```bash
  pip install empeaks-3.0.0-cp311-abi3-macosx_*_universal2.whl
  ```

* **Linux (x86_64)**
  ```bash
  pip install empeaks-3.0.0-cp311-abi3-manylinux_*_x86_64.whl
  ```

**2. Install via PyPI (Currently Outdated)**

You can also install EMPeaks from PyPI using pip:
```bash
pip install EMPeaks
```

> [!WARNING]
> Due to a current issue with PyPI, the `pip install EMPeaks` command may install an older version, and updating to v3.0.x via PyPI is temporarily unavailable. Please use the wheel installation from GitHub Releases to get the latest 3.0.x features.

### Usage
After installation, you can launch the new GUI application by running the following command:
```bash
empeaks deck
```

## Version 2.2.x (Deterministic Annealing & TSDC mixture model)
In version 2.2.x, fitting model of Thermally Stimulated Depolarization Current(TSDC) 
and Deterministic Annealing with Dirichlet prior for mixing ratio estimation is implemented.

You can refer the details of the implementation in these papers;
* Deterministic Annealing: [Sci. Tech. Adv. Mater. meth. 4, 2373046 (2024).](https://doi.org/10.1080/27660400.2024.2373046);
* TSDC modeling: [Sci. Tech. Adv. Mater. meth. 5, 2441102 (2025).](https://doi.org/10.1080/27660400.2024.2441102)

### TSDC modeling
TSDC modeling is available with a same way to use other models like Gaussian mixture models.
You can test the model by example object as follows:
```python
from EMPeaks import TSDCMixture

tsdc = TSDCMixture.TSDCMixtureModel()
examples = TSDCMixture.Tests.Example(K=4)

examples.adapted_em()
examples.leastsq()
```
The method of examples.adapted_em() executes fitting of TSDC mixture model via EM algorithm. 
The method of examples.leastsq_tau0() demonstrates the fitting of TSDC mixture model via 
least-square method for the variables of $E_a$, $T_p$, and $\pi$ in each component. 
$E_a$, $T_p$, and $\pi$ represent activation energy, peak temperature, and mixture ratio, respectively.

### Deterministic Annealing
Deterministic Annealing is a kind of sparse modeling. We can select important peak component 
automatically by Dirichlet prior for mixture ratio. First, enough peak number $K$ should set.
Dirichlet prior conducts mixture ratio of redundant components to zero. 
It is implemented in EMCore/_em_core.py. 
Deterministic annealing is available for all mixture models.
For example, following code shows how to use deterministic annealing 
with Gaussian mixture models.
```python
from EMPeaks import GaussianMixture

x = np.load("energy.dat")
y = np.load("intensity.dat")

gmm = GaussianMixture.GaussianMixtureModel(K=10, background='linear')
gmm.Dirichlet_alpha = 0.5
gmm.deterministic_annealing(x, y)
```
In default, Dirichlet_alpha=1.0. 
Please change it to the number less than 1.0 if you want to introduce it, for example, 0.5.

## Version 2.1.x (Background Subtraction)
In version 2.1.x, Automated background subtraction is implemented. Following background models are available now.
* uniform: uniform background model
* linear: linear background model (positive gradient)
* ramp_sum: Ramp-Sum background model

The details of these models are explained in this paper,
[Sci. Tech. Adv. Mater. Method 3,  2159753 (2023).](https://www.tandfonline.com/doi/abs/10.1080/27660400.2022.2159753)

Background models are easily implemented into model instance as follows;
```python
from EMPeaks import GaussianMixture
gmm = GaussianMixture.GaussianMixtureModel(K=3, background='uniform')
```
Keywords to set the background models are ```uniform```, ```linear```, ```ramp_sum```.

## Version 2.0.x
In version 2.0.x, Gaussian Mixture Model (GMM), Lorentzian Mixture Model (LMM), 
Pseudo Voigt Mixture model (PVMM), and Doniach-Sunijic Miture model (DSMM).
In principle, these combination models are also available but not implemented yet.

From this version, each model has the same functions but differ from version 1, 
though functions and classes in version 1 still work. Sample codes to import 
these models are followings for instance:
```python
from EMPeaks import GaussianMixture
gmm = GaussianMixture.GaussianMixtureModel(K=3)
```
```python
from EMPeaks import LorentzianMixture
lmm = LorentzianMixture.LorentzianMixtureModel(K=2)
```
Mixture model object includes a single model object.
These packages also have a class 
for single Gaussian, Lorentizan, pseudo Voigt, and DS models.
For example,
```python
from EMPeaks import GaussianMixture
gm = GaussianMixture.Gaussian(x_min=-100, x_max=100, sigma_min=0.1, sigma_max=10)
```

In version 2, we do not implement the class for optimization. 
Instead,all model classes has functions to optimize the parameters 
to fit the target data.
```python
from EMPeaks import GaussianMixture
import numpy as np

x = np.load("energy.dat")
y = np.load("intensity.dat")

gmm = GaussianMixture.GaussianMixtureModel(K=3)
gmm.fit(x, y)
# if you want to sample some initial guess and choose the highest likelihood model,
gmm.sampling(x, y, trial=10)
```
After fitting, you can plot both raw data and fitted model as follows:
```python
gmm.plot(x, y)
```

---------------
&copy; 2020-2023 National Institute of Advanced Industrial Science and Technology (AIST)\
&copy; 2024-2026 Yasunobu Ando in Science Tokyo