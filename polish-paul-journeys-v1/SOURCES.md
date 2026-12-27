# 部品の由来と利用範囲

すべての造形と描画はコードによる。画像生成サービス、外部の人物記録、フォント、背景写真、音源は使用していない。見比べ用の写真・作品はモデルにも ZIP にも含めていない。

## 既存部品

同じプロジェクトの生成部品に、人物と衣服、動き、臨時の道具、海、岸、火、光を組み合わせた。既存モデルには独立した再許諾を付けていない。新規コードと説明は MIT（LICENSE）。既存部分はそれぞれの元の条件に従う。組み直す場合は次の各フォルダをローカルの同じ親ディレクトリ inputs/ の直下に置く。

|フォルダ|リポジトリと固定版|使った箇所と条件|
|---|---|---|
|journeys-v2|[bible-props](https://github.com/clarityframework/bible-props/tree/cbafdc58e239ee374f766ed3fa4ce43d859863c9)|assets/via.glb の道、墓、標と植生。既存の自作生成部品|
|ships-v2|[bible-props](https://github.com/clarityframework/bible-props/tree/03a4a71a20ee3e1a0edfcfcc4fc503324279419d)|models/ の quay、trader、grain の GLB。既存の自作生成部品。船は長さ18.6 m と36 m の静止姿勢を使用。港の帆、操舵具等を外した|
|rome-1c-4c-v1|[bible-props](https://github.com/clarityframework/bible-props/tree/fd10876c888214a29cdc010f3e7536e6a75d6215)|models/ の forum64、rental64 の GLB。既存の自作生成部品。periods.csv と照合し同時代の型を選択|
|listening-crowd-v1|[morphstage](https://github.com/proofgauge/morphstage/tree/0102158df2a5698896d722df7228a3e1fc8b3928)|MIT。points/stand30.npz の生成済み配置の最初の12人から8人の初期腰位置の水平成分のみ使用|
|motion-people-v4|[morphstage](https://github.com/proofgauge/morphstage/tree/94acdb0a1a26249dee9663269b0b294f056fb095)|MIT の pose.py と wardrobe.py の肘の解き方と袖を参考に再実装。参照のみで実行時入力は不要。記録や曲線データは不使用|
|scene-integration-v1|[bible-props](https://github.com/clarityframework/bible-props/tree/6a31ac071dd3f21d99e7fcd088c44a9efb48fd75)|MIT。入出力、光、接触計算、GLB 検査を改変して同梱。追加取得不要|

## 見比べた資料

各館の個別公開表示、[Poly Haven の条件](https://polyhaven.com/license)を確認。写真や版画の明暗、表面、姿を比較した。制作年や土地の異なる資料もあり、古代の衣装や建物の根拠にはしていない。

|対象|資料|条件と観察点|
|---|---|---|
|道|[CMA 1927.123](https://www.clevelandart.org/art/1927.123)|CC0、石と衣の明暗|
|港|[板材](https://polyhaven.com/a/dark_wooden_planks)|CC0、板ごとの色、木口の影|
|船|[麻](https://polyhaven.com/a/rough_linen)|CC0、織り目と斜光の散り方|
|岸|[海辺の砂](https://polyhaven.com/a/coast_sand_01)|CC0、粒の大きさと疎密|
|広場|[CMA 1981.14](https://www.clevelandart.org/art/1981.14)|CC0、建物の影の中の人の分離|
|室内|[CMA 2021.208.a](https://www.clevelandart.org/art/2021.208.a)|CC0、布のひだ、人物の輪郭と色|

## 外部の道具

実行ファイル、外部ライブラリとも同梱しない。Python は PSF、NumPy と SciPy は BSD、Pillow は HPND 系、OpenCV と Embree 4 と gltf-validator は Apache-2.0、Node.js は MIT。GNU Make と GCC は GPL、libgomp には GCC Runtime Library Exception がある。FFmpeg は構成により LGPL/GPL、ここで使った libx264 有効版と x264 は GPL。
