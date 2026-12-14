// EMPeaks-XRD（EMPeaks の非公式フォーク）マニュアル
// 手元で見る: npm run dev → http://localhost:5173/
// GitHub Pages では DOCS_BASE=/<repo>/ を渡してビルドする（.github/workflows/manual.yml）
import { defineConfig } from 'vitepress'
import { tabsMarkdownPlugin } from 'vitepress-plugin-tabs'

const base = process.env.DOCS_BASE ?? '/'
const REPO = 'https://github.com/matumot/EMPeaks-XRD'

export default defineConfig({
  base,
  lang: 'ja-JP',
  title: 'EMPeaks-XRD（非公式）',
  description: 'EMPeaks（スペクトル適応 EM によるピーク分離）に XRD 拡張を足した非公式フォークの日本語マニュアル',
  cleanUrls: true,
  lastUpdated: true,
  markdown: {
    math: true,
    config(md) {
      md.use(tabsMarkdownPlugin)
    },
  },
  themeConfig: {
    nav: [
      { text: 'はじめに', link: '/guide/what-is' },
      { text: 'EMPeaks の基本', link: '/guide/core-basics' },
      { text: 'XRD', link: '/guide/quickstart' },
      { text: 'リリース', link: `${REPO}/releases` },
    ],
    sidebar: [
      {
        text: 'はじめに',
        items: [
          { text: 'EMPeaks-XRD とは', link: '/guide/what-is' },
          { text: '1. 準備（インストール）', link: '/guide/setup' },
        ],
      },
      {
        text: 'EMPeaks の基本',
        items: [
          { text: '2. ピーク分離の基本（Python）', link: '/guide/core-basics' },
          { text: '3. ピークの形と背景のモデル', link: '/guide/core-models' },
          { text: '4. フィットの方法を選ぶ', link: '/guide/core-methods' },
          { text: '5. GUI（empeaks deck）', link: '/guide/gui' },
        ],
      },
      {
        text: 'XRD 拡張（EMPeaks.XRD）',
        items: [
          { text: '6. すぐ試す（合成データ）', link: '/guide/quickstart' },
          { text: '7. ピーク表を作る', link: '/guide/peak-table' },
          { text: '8. 1 本をフィットする', link: '/guide/fit-one' },
          { text: '9. たくさんのプロファイルをまとめて', link: '/guide/series' },
          { text: '10. Python から使う', link: '/guide/python' },
          { text: '11. 計算のしくみ', link: '/guide/how-it-works' },
          { text: '12. 出力の見方（CSV の列）', link: '/guide/output' },
        ],
      },
      {
        text: '困ったとき・そのほか',
        items: [
          { text: '13. 困ったとき', link: '/guide/troubleshooting' },
          { text: '14. ライセンス・引用・データの扱い', link: '/guide/license' },
          { text: '15. 開発する人へ', link: '/guide/development' },
        ],
      },
    ],
    outline: { level: [2, 3], label: 'このページの内容' },
    docFooter: { prev: '前のページ', next: '次のページ' },
    lastUpdated: { text: '最終更新' },
    search: { provider: 'local' },
    socialLinks: [{ icon: 'github', link: REPO }],
    footer: {
      message:
        'EMPeaks（© AIST, © Yasunobu Ando / Science Tokyo, BSD-3-Clause）の非公式なフォークです。本家の作者・機関によるものではありません。',
    },
  },
})
