---
layout: home
title: "EMPeaks guide: peak fitting and XRD crystallinity in Python"
description: "How to use EMPeaks, a Python peak fitting package (basics, models, fitting methods, GUI), and its extension EMPeaks-XRD for crystallinity from XRD (X-ray diffraction) profiles. An unofficial fork; not the official EMPeaks manual."

hero:
  name: EMPeaks-XRD
  text: An unofficial fork of EMPeaks with an XRD extension
  tagline: An English manual for EMPeaks, a peak separation package based on spectrum-adapted EM, and for its extension (EMPeaks.XRD) that finds the crystallinity from XRD profiles.
  actions:
    - theme: brand
      text: Get started
      link: /en/guide/what-is
    - theme: alt
      text: Try XRD now
      link: /en/guide/quickstart

features:
  - title: Spectrum-adapted EM (EMPeaks core)
    details: It treats the intensity as a histogram of counts and separates peaks by maximum likelihood estimation of a mixture distribution. It is robust to initial values and processes many spectra quickly.
    link: /en/guide/core-basics
    linkText: Peak separation basics
  - title: Many peak and background shapes (EMPeaks core)
    details: Gaussian, Lorentzian, pseudo-Voigt, Voigt, Doniach–Šunjić, and TSDC. Backgrounds include uniform, linear, Ramp-Sum, and B-spline. A GUI (empeaks deck) is also included.
    link: /en/guide/core-models
    linkText: List of models
  - title: XRD extension (added in this fork)
    details: Per-peak constraints (position ±0.2°, width, η), separation of crystalline and amorphous parts, crystallinity, and batch processing of many profiles (such as depth scans) at about 0.5 s per profile.
    link: /en/guide/quickstart
    linkText: Try XRD now
---

::: warning This is an unofficial fork
This site and the package `empeaks-xrd` are an **unofficial fork** of [EMPeaks](https://github.com/yasunobu-ando/EMPeaks) (AIST; Yasunobu Ando, Science Tokyo). They are not made or endorsed by the upstream authors or institutions. For the latest upstream information, see the upstream repository.
:::
