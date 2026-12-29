// EMPeaks-XRD（EMPeaks の非公式フォーク）マニュアル（日本語 / English）
// 手元で見る: npm run dev → http://localhost:5173/
// GitHub Pages では DOCS_BASE=/<repo>/ を渡してビルドする（.github/workflows/manual.yml）
// 英語版は docs/en/ の下に、日本語版と同じファイル名で置く。
import { defineConfig, type DefaultTheme, type HeadConfig } from 'vitepress'
import { tabsMarkdownPlugin } from 'vitepress-plugin-tabs'

const base = process.env.DOCS_BASE ?? '/'
const REPO = 'https://github.com/matumot/EMPeaks-XRD'

// 検索エンジン向け。SITE は公開先の URL（最後の / も必要）
const SITE = 'https://matumot.github.io/EMPeaks-XRD/'
// 所有確認の「HTML タグ」の content="..." の中身。空なら出力しない
const GOOGLE_SITE_VERIFICATION = 'iAPErEx2HcDuI_hPnufxLvxK5nht6gswZ4fiBBG3zaI' // Google Search Console
const BING_SITE_VERIFICATION = '7DC2497DC683DB3A8A43BCCAA0224EB9' // Bing Webmaster Tools（Google からインポートするなら不要）

const verificationTags: HeadConfig[] = [
  ['google-site-verification', GOOGLE_SITE_VERIFICATION],
  ['msvalidate.01', BING_SITE_VERIFICATION],
]
  .filter(([, content]) => content)
  .map(([name, content]) => ['meta', { name, content }])

/** 'guide/setup.md' → 'https://.../guide/setup'、'en/index.md' → 'https://.../en/' */
function pageUrl(relativePath: string): string {
  return SITE + relativePath.replace(/(^|\/)index\.md$/, '$1').replace(/\.md$/, '')
}

// SNS などで共有したときに出る画像（合成データのフィット例）
const SHARE_IMAGE = { url: `${SITE}img/fit_one.png`, width: '1080', height: '552' }

/** 検索エンジンに「これは Python のソフトウェア」と伝える情報（schema.org）。トップページにだけ入れる */
function softwareJsonLd(description: string, lang: 'ja' | 'en'): HeadConfig {
  const data = {
    '@context': 'https://schema.org',
    '@type': ['SoftwareApplication', 'SoftwareSourceCode'],
    '@id': `${SITE}#software`,
    name: 'EMPeaks-XRD',
    description,
    url: pageUrl(lang === 'en' ? 'en/index.md' : 'index.md'),
    image: SHARE_IMAGE.url,
    applicationCategory: 'ScientificApplication',
    operatingSystem: 'Windows, macOS, Linux',
    programmingLanguage: 'Python',
    runtimePlatform: 'Python 3.11+',
    codeRepository: REPO,
    downloadUrl: `${REPO}/releases`,
    license: 'https://spdx.org/licenses/BSD-3-Clause.html',
    isAccessibleForFree: true,
    keywords: 'EMPeaks, XRD, X-ray diffraction, crystallinity, peak fitting, pseudo-Voigt, EM algorithm',
    maintainer: { '@type': 'Person', name: 'matumot', url: 'https://github.com/matumot' },
    // 非公式フォークなので、元のソフトウェアと作者を示す
    isBasedOn: {
      '@type': 'SoftwareSourceCode',
      name: 'EMPeaks',
      codeRepository: 'https://github.com/yasunobu-ando/EMPeaks',
      author: { '@type': 'Person', name: 'Yasunobu Ando' },
    },
  }
  // "<" を残すと </script> で途切れるおそれがある
  return ['script', { type: 'application/ld+json' }, JSON.stringify(data).replace(/</g, '\\u003c')]
}

function sidebarJa(): DefaultTheme.SidebarItem[] {
  return [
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
  ]
}

function sidebarEn(): DefaultTheme.SidebarItem[] {
  return [
    {
      text: 'Introduction',
      items: [
        { text: 'What is EMPeaks-XRD?', link: '/en/guide/what-is' },
        { text: '1. Setup (installation)', link: '/en/guide/setup' },
      ],
    },
    {
      text: 'EMPeaks basics',
      items: [
        { text: '2. Peak separation basics (Python)', link: '/en/guide/core-basics' },
        { text: '3. Peak shape and background models', link: '/en/guide/core-models' },
        { text: '4. Choosing a fitting method', link: '/en/guide/core-methods' },
        { text: '5. GUI (empeaks deck)', link: '/en/guide/gui' },
      ],
    },
    {
      text: 'XRD extension (EMPeaks.XRD)',
      items: [
        { text: '6. Quick start (synthetic data)', link: '/en/guide/quickstart' },
        { text: '7. Making a peak table', link: '/en/guide/peak-table' },
        { text: '8. Fitting one profile', link: '/en/guide/fit-one' },
        { text: '9. Fitting many profiles at once', link: '/en/guide/series' },
        { text: '10. Using it from Python', link: '/en/guide/python' },
        { text: '11. How it works', link: '/en/guide/how-it-works' },
        { text: '12. Reading the output (CSV columns)', link: '/en/guide/output' },
      ],
    },
    {
      text: 'Troubleshooting and more',
      items: [
        { text: '13. Troubleshooting', link: '/en/guide/troubleshooting' },
        { text: '14. License, citation, and data handling', link: '/en/guide/license' },
        { text: '15. For developers', link: '/en/guide/development' },
      ],
    },
  ]
}

export default defineConfig({
  base,
  cleanUrls: true,
  lastUpdated: true,
  head: verificationTags,
  sitemap: { hostname: SITE },
  // 正規の URL、日本語版・英語版の対応（同じファイル名で対になっている）、共有用の情報を示す
  transformHead({ pageData, title, description }) {
    if (pageData.isNotFound) return []
    const ja = pageData.relativePath.replace(/^en\//, '')
    const isEn = pageData.relativePath.startsWith('en/')
    const link = (attrs: Record<string, string>): HeadConfig => ['link', attrs]
    const og = (property: string, content: string): HeadConfig => ['meta', { property: `og:${property}`, content }]
    return [
      link({ rel: 'canonical', href: pageUrl(pageData.relativePath) }),
      link({ rel: 'alternate', hreflang: 'ja', href: pageUrl(ja) }),
      link({ rel: 'alternate', hreflang: 'en', href: pageUrl(`en/${ja}`) }),
      link({ rel: 'alternate', hreflang: 'x-default', href: pageUrl(`en/${ja}`) }),
      og('type', ja === 'index.md' ? 'website' : 'article'),
      og('site_name', 'EMPeaks-XRD'),
      og('title', title),
      og('description', description),
      og('url', pageUrl(pageData.relativePath)),
      og('locale', isEn ? 'en_US' : 'ja_JP'),
      og('locale:alternate', isEn ? 'ja_JP' : 'en_US'),
      og('image', SHARE_IMAGE.url),
      og('image:width', SHARE_IMAGE.width),
      og('image:height', SHARE_IMAGE.height),
      og('image:alt', isEn ? 'Example XRD fit (synthetic data)' : 'XRD フィットの例（合成データ）'),
      ['meta', { name: 'twitter:card', content: 'summary_large_image' }],
      ...(ja === 'index.md' ? [softwareJsonLd(description, isEn ? 'en' : 'ja')] : []),
    ]
  },
  markdown: {
    math: true,
    config(md) {
      md.use(tabsMarkdownPlugin)
    },
  },
  locales: {
    root: {
      label: '日本語',
      lang: 'ja-JP',
      title: 'EMPeaks-XRD（非公式）',
      description: 'EMPeaks（スペクトル適応 EM によるピーク分離）に XRD 拡張を足した非公式フォークのマニュアル',
      themeConfig: {
        nav: [
          { text: 'はじめに', link: '/guide/what-is' },
          { text: 'EMPeaks の基本', link: '/guide/core-basics' },
          { text: 'XRD', link: '/guide/quickstart' },
          { text: 'リリース', link: `${REPO}/releases` },
        ],
        sidebar: sidebarJa(),
        outline: { level: [2, 3], label: 'このページの内容' },
        docFooter: { prev: '前のページ', next: '次のページ' },
        lastUpdated: { text: '最終更新' },
        langMenuLabel: '言語',
        returnToTopLabel: 'ページの先頭へ',
        sidebarMenuLabel: 'メニュー',
        darkModeSwitchLabel: '表示',
        footer: {
          message:
            'EMPeaks（© AIST, © Yasunobu Ando / Science Tokyo, BSD-3-Clause）の非公式なフォークです。本家の作者・機関によるものではありません。',
        },
      },
    },
    en: {
      label: 'English',
      lang: 'en-US',
      link: '/en/',
      title: 'EMPeaks-XRD (unofficial)',
      description: 'Manual of an unofficial fork of EMPeaks (peak fitting by spectrum-adapted EM) with an XRD extension',
      themeConfig: {
        nav: [
          { text: 'Introduction', link: '/en/guide/what-is' },
          { text: 'EMPeaks basics', link: '/en/guide/core-basics' },
          { text: 'XRD', link: '/en/guide/quickstart' },
          { text: 'Releases', link: `${REPO}/releases` },
        ],
        sidebar: sidebarEn(),
        outline: { level: [2, 3], label: 'On this page' },
        footer: {
          message:
            'An unofficial fork of EMPeaks (© AIST, © Yasunobu Ando / Science Tokyo, BSD-3-Clause). Not made or endorsed by the EMPeaks authors.',
        },
      },
    },
  },
  themeConfig: {
    search: {
      provider: 'local',
      options: {
        locales: {
          root: { translations: { button: { buttonText: '検索', buttonAriaLabel: '検索' } } },
        },
      },
    },
    socialLinks: [{ icon: 'github', link: REPO }],
  },
})
