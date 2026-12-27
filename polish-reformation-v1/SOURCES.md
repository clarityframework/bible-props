# 資料と利用範囲

2026-12-27 確認。形、材質、衣服、筆線、炎はコード生成。外部の写真や書体、動作データは含めていない。下記の本文と数値以外の寸法、光、色、布のたるみ、立ち位置はすべて ours。特定の建物の測量結果ではない。

|参照先|利用条件と参照範囲|
|---|---|
|[reformation-v2](https://github.com/clarityframework/bible-props/tree/8fbe4b7d28eabb5db683a46ecdfd671f1d2db3f4/reformation-v2)|見開きの層と背、紙を起こす方向、荷を麻紐で留める位置の比較。形や画像の転用なし|
|[reformation-v1](https://github.com/proofgauge/morphstage/tree/3bbcd41b04f3a5fccea72c4f8d6612b572ec886b/reformation-v1) と [clothes-1500-1900-v1](https://github.com/proofgauge/morphstage/tree/8933b4a67751a03ecac9c210aee12389c07f5580/clothes-1500-1900-v1)|1520年頃を目安に帽子、袖、裾、襟と立位・座位での違いを照合。後代の大きな襞襟を避けた。コードや画像の転用なし|
|[筆記具の比較](https://github.com/proofgauge/propmesh/tree/16e279bd42416f567bf3c9f1a78f60ba1e7a7bb8)|筆線の曲面への載せ方、字母の並び、紙の端を比較。書体も道具も新規に設計|
|[古代ギリシャ語本文](https://ebible.org/grcbrent/GEN01.htm) と[公有の表示](https://ebible.org/details.php?id=grcbrent)|創世記1章1節から2節途中まで。大文字、分かち書き、句読点と記号を省いた抜粋。16世紀の活字の忠実な再現ではない。戸の見出しは討論の意味のラテン語一般名詞で U を V にした。それ以外の小さい本文は版面の密度を示す線|
|[polish-easter-v1](https://github.com/clarityframework/bible-props/tree/7a15d8a129ff42944f16acb4d79130f5cca3adfc/polish-easter-v1)|MIT。形状処理、材質、衣服の折り、描画、検査と書き出しを改修。利用許諾と権利表示を継承|
|[1514年の室内 336229](https://www.metmuseum.org/art/collection/search/336229) と [1521年の机 364779](https://www.metmuseum.org/art/collection/search/364779)|下記の CC0。側窓、机、横梁、書物と手の重なりを目視比較|
|[工房 348296](https://www.metmuseum.org/art/collection/search/348296) と [389891](https://www.metmuseum.org/art/collection/search/389891)|同上。1642年の別方式の版画工房なので、干した紙と作業者の配置だけを参照。木のねじと平らな圧盤は活版用に設計した静止模型|
|[衣服 391211](https://www.metmuseum.org/art/collection/search/391211)・[391271](https://www.metmuseum.org/art/collection/search/391271)・[371024](https://www.metmuseum.org/art/collection/search/371024)|同上。端の折り、頭布、帽子と腰回りの比率を比較|
|[広場 416877](https://www.metmuseum.org/art/collection/search/416877)・[卓を囲む人 431386](https://www.metmuseum.org/art/collection/search/431386)|同上。人物と建物、卓を囲む人の間隔を比較。年代の直接の根拠にはしない|

[美術館の公開方針](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) に従い、各レコードで公有と確認した CC0 図版だけを比較した。掲示、牢の机、食卓は場面の例であり、個別の歴史的な出来事の立証を目的にしていない。

## 道具

実行環境のパッケージを使う。外部のプログラムは配布しない。[Embree 4](https://github.com/RenderKit/embree/blob/master/LICENSE.txt) は Apache-2.0。

| 使用箇所 | 道具と条件 |
|---|---|
| 生成・読み戻し | [Python](https://docs.python.org/3/license.html) は PSF、[NumPy](https://numpy.org/doc/stable/license.html) と [SciPy](https://github.com/scipy/scipy/blob/main/LICENSE.txt) は修正BSD系、[Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) は HPND |
| コンパイル | [GCC](https://gcc.gnu.org/onlinedocs/libstdc++/manual/license.html) は GPLv3 系、標準ライブラリにはランタイム例外。[GNU Make](https://www.gnu.org/software/make/) は GPLv3 以降 |
| 動画 | [FFmpeg と ffprobe](https://ffmpeg.org/legal.html) は構成に応じて LGPL または GPL。ここでは GPL 構成で [x264](https://www.videolan.org/developers/x264.html) を利用。H.264 の利用条件は配布先で確認する |
| 別系統の検査 | [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) は Apache-2.0、[Node.js](https://github.com/nodejs/node/blob/main/LICENSE) は MIT と同梱物の各条件。いずれも検査時のみ |
