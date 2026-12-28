---
layout: home
title: "XRD の結晶化度とピーク分離（Python）"
description: "XRD（X線回折）プロファイルのピーク分離と結晶化度の計算を行う Python パッケージ EMPeaks-XRD の日本語マニュアル。疑フォークト関数によるフィッティング、多数のプロファイルの一括処理、GUI の使い方を説明します。EMPeaks の非公式フォークです。"

hero:
  name: EMPeaks-XRD
  text: EMPeaks に XRD 拡張を足した非公式フォーク
  tagline: スペクトル適応 EM によるピーク分離パッケージ EMPeaks の使い方と、XRD プロファイルから結晶化度を求める拡張（EMPeaks.XRD）の日本語マニュアルです。
  actions:
    - theme: brand
      text: はじめに
      link: /guide/what-is
    - theme: alt
      text: XRD をすぐ試す
      link: /guide/quickstart

features:
  - title: スペクトル適応 EM（EMPeaks 本体）
    details: 強度をカウントのヒストグラムとみなし、混合分布の最尤推定としてピークを分けます。初期値に強く、たくさんのスペクトルを速く処理できます。
    link: /guide/core-basics
    linkText: ピーク分離の基本へ
  - title: いろいろなピークと背景（EMPeaks 本体）
    details: ガウス、ローレンツ、疑フォークト、フォークト、Doniach–Šunjić、TSDC。背景は一様、一次関数、Ramp-Sum、B スプラインなど。GUI（empeaks deck）もあります。
    link: /guide/core-models
    linkText: モデルの一覧へ
  - title: XRD 拡張（このフォークで追加）
    details: ピークごとの拘束（位置 ±0.2°、幅、η）、結晶性と非晶性の区別、結晶化度、深さ方向の走査など、たくさんのプロファイルを 1 本 0.5 秒ほどでまとめて処理。
    link: /guide/quickstart
    linkText: XRD をすぐ試す
---

::: warning 非公式なフォークです
このサイトとパッケージ `empeaks-xrd` は、[EMPeaks](https://github.com/yasunobu-ando/EMPeaks)（産総研、東京科学大 安東康伸）の **非公式なフォーク** です。本家の作者・機関が作ったり、保証したりしているものではありません。本家の最新情報は本家のリポジトリを見てください。
:::
