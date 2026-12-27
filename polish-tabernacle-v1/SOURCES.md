# 数値の根拠と利用条件

2026-12-27 確認。全ての形状・表面・動きはコードで生成した。資料の文章、写真、布柄、既存の模型や記録した動作のデータは収録していない。

|資料|参照した事柄と範囲|
|---|---|
|[ot-places-v2](https://github.com/clarityframework/bible-props/tree/68bd43a43b9cb3e187c8a8993abf86d236765b43/ot-places-v2)、[temple-1c-v1](https://github.com/clarityframework/bible-props/tree/84db8ad75caea0f85a4c304c73658f1081eaa405/temple-1c-v1)|前者の寸法表と方位、後者の人と建物の縮尺を照合した。時代の異なる後者の建築は配置していない|
|[robe-fit-medieval-ot-v2](https://github.com/proofgauge/morphstage/tree/9a098eb364791a9d3e9fdf98b30fa8da9ce62746/robe-fit-medieval-ot-v2)、[listening-crowd-v1](https://github.com/proofgauge/morphstage/tree/0102158df2a5698896d722df7228a3e1fc8b3928/listening-crowd-v1)|衣の裾と肩の重ね方、近くの二人と遠い集団での間隔を比較。いずれも観察のみ|
|[polish-easter-v1](https://github.com/clarityframework/bible-props/tree/7a15d8a129ff42944f16acb4d79130f5cca3adfc/polish-easter-v1)|MIT。座標変換、人体と布、光、地形、接触、動画、試験と書き出しのコードを分離して調整。権利表示を LICENSE に保存|
|[出エジプト記 25](https://ebible.org/eng-web/EXO25.htm)・[26](https://ebible.org/eng-web/EXO26.htm)・[27](https://ebible.org/eng-web/EXO27.htm)・[30](https://ebible.org/eng-web/EXO30.htm)|[公有の WEB Classic](https://ebible.org/eng-web/copyright.htm) の寸法と材。囲い100×50、板20枚を幅1.5ずつ、室幅10、仕切りを入口から20、机は長2・幅1・高1.5。机を北、七灯を南に置いた。単位はキュビトで、1を0.4572 m と仮定|
|[レビ記 16](https://ebible.org/eng-web/LEV16.htm)・[24](https://ebible.org/eng-web/LEV24.htm)|同じ公有版。年ごとの儀礼の亜麻衣と巻き布、パン12個を6個ずつ二列に分ける指定。上下に重ねる形、鉢二つの位置は解釈|
|[列王記上 6](https://ebible.org/eng-web/1KI06.htm)・[7](https://ebible.org/eng-web/1KI07.htm)|同上。内法60×20×30、奥の20を区切り、金の表面、植物の彫り、左右五基ずつの灯。枝数、扉の分割と反射率は試案|
|[彩色の比較 544641](https://www.metmuseum.org/art/collection/search/544641)、[行列路の獅子 322585](https://www.metmuseum.org/art/collection/search/322585)|[同館の公開画像の扱い](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) による CC0 の視覚資料。顔料・輪郭と青釉の色・目地を比較。獅子は行列路から入口へ寄せた表現。発掘位置の復元ではない|

高窓、柱数、王座と頭飾り、織りの翼、幕外の天幕の間隔、路面と山の高さ、灯の高さと明るさは作図用に決めた。外装は見える側を中心に組んだ。観察用の建築断面であり施工図としては使えない。
## 道具

実行環境のパッケージを使う。外部のプログラムは配布しない。[Embree 4](https://github.com/RenderKit/embree/blob/master/LICENSE.txt) は Apache-2.0。

| 使用箇所 | 道具と条件 |
|---|---|
| 生成・読み戻し | [Python](https://docs.python.org/3/license.html) は PSF、[NumPy](https://numpy.org/doc/stable/license.html) と [SciPy](https://github.com/scipy/scipy/blob/main/LICENSE.txt) は修正BSD系、[Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) は HPND |
| コンパイル | [GCC](https://gcc.gnu.org/onlinedocs/libstdc++/manual/license.html) は GPLv3 系、標準ライブラリにはランタイム例外。[GNU Make](https://www.gnu.org/software/make/) は GPLv3 以降 |
| 動画 | [FFmpeg と ffprobe](https://ffmpeg.org/legal.html) は構成に応じて LGPL または GPL。ここでは GPL 構成で [x264](https://www.videolan.org/developers/x264.html) を利用。H.264 の利用条件は配布先で確認する |
| 別系統の検査 | [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) は Apache-2.0、[Node.js](https://github.com/nodejs/node/blob/main/LICENSE) は MIT と同梱物の各条件。いずれも検査時のみ |
