# 5. GUI（empeaks deck）

EMPeaks には、ブラウザで操作する GUI（**EMPeaks Deck**、Streamlit 製）が付いています。データを読みこみ、モデルを選んで、図を見ながらフィットできます。

## 起動する

```powershell
empeaks deck
```

ブラウザで `http://localhost:8501` が開きます。開かないときは、自分でこの URL を開きます。ポートを変えるときは `empeaks deck --port 8502` です。終わるときは、ターミナルで Ctrl+C を押します。

左上の「言語」で、English と日本語を切り替えられます。

## 使い方の流れ

1. **データアップロード**：左の欄から CSV か Excel（`.xlsx`）のファイルを読みこみます。
2. **データ ダッシュボード**：X 変数と Y 変数にする列を選び、「x範囲」でフィットする範囲をしぼります。
3. **EMPeaks パラメータ**（左の欄）
   - 混合モデル選択：ガウス、ローレンツ、疑フォークト、Doniach–Šunjić、フォークト、TSDC
   - K（ピーク数、1〜10）
   - 背景モデル選択：none、uniform、linear、squareroot、ramp_sum、b_spline（B スプラインや Ramp-Sum では、その設定も出ます）
   - フィッティング手法：sampling（乱数の初期値で何回か試す）か deterministic_annealing（Dirichlet Alpha も設定）。TSDC では leastsq なども選べます。
   - 試行回数、収束閾値、最大反復回数
4. **最適化開始** を押します。
5. **フィッティング ダッシュボード**：全体モデル、ピーク 1 本ずつ、背景を、チェックで切り替えて表示します。対数尤度、RMSE、処理時間も出ます。
6. **エクスポート**：フィット結果（JSON）と図のデータ（CSV）をダウンロードできます。

::: info XRD 拡張は GUI にはまだありません
XRD 拡張（ピーク表による拘束、結晶化度、まとめ処理）は、いまはコマンド（`empeaks xrd`）と Python から使います。
:::
