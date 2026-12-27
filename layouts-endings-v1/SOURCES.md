# 出どころと条件

[部品の版](inputs.csv) は使用した枝と入力の場所を示す。「許諾」の行は持ち主の許諾で構図に組み込んだ。元の部品に対して別用途の許諾を付け替えるものではない。新しいコードと配置は [MIT](LICENSE)。

- 群衆の人形を6姿勢にして保存。手を離す姿の肘と手首、歩幅と足の場所を指定し、衣の下の脚と胴を補った。画面用の手足と衣は同じ人形の一部として使う。
- 器、食べ物、旅袋と腰掛けには遠景用の形と表面を使用。腰掛けには座板を追加した。石の容器は差し替え用。円盤は入口の石から、岩と山は石灰岩の形から三角形を減らして色を付けた。個別の遺跡や地域の復元には使えない。
- 空が中心となる5案では、公開された計算表から太陽か月の高度、光の色と視直径を読み取った。方位を画面に合わせて回し、主光の色に57%混ぜた。星表や写真を使っていない。
- [描画と構図帳の前版](https://github.com/clarityframework/bible-props/tree/df01094a437c1da26ed1855ebe44f85fb79c2c89) を変更。格子や屋外の投影、海の反射、雲、町の窓、床、建具、糸杉、綴じ本、卓はコードで構成した。
- [参考作品](参考.csv) は [メトロポリタン美術館の Open Access](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) で CC0 の作品を選んだ。構図の観察だけに用い、画像は組み込んでいない。

Python は PSF、NumPy と SciPy は BSD-3-Clause、Pillow は HPND、GCC と OpenMP は GPL と実行時例外、Embree 4 は Apache-2.0、fast-simplification は MIT。組版用の Playwright は Apache-2.0、Chromium は BSD 系、Noto は OFL 1.1。検査用 ImageMagick は ImageMagick License、glTF Validator と OpenCV は Apache-2.0、Numba は BSD-2-Clause。ソフトウェア本体やフォントは同梱していない。
