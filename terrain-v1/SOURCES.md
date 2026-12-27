# 資料と生成条件

## 地形の出どころ

|対象|根拠・生成法|利用条件|
|---|---|---|
|高度と水域| `landforms.py` の座標関数、帯状の侵食面、楕円状の山体、曲がる川筋と重ね合わせた乱数場から計算|独自生成。地図、衛星写真、数値標高モデルの読み込みなし。|
|雨水と道| `basin.py` で8方向の流下先と上流の面積を計算。路線選択は辺の長さと勾配を費用とした最短経路。|数式を実装。既製の流域、道路網、地名や位置の記録は含まない。|
|地面の色、粒、ひび、石、足跡、村| `surface.py` の色関数、分割図形と立体。 `light.cpp` が光、空、霞、水面の反射を計算。|独自生成。写真、描画用素材、音声の取り込みなし。|
|植物の位置|地表の高さ、勾配、湿り、畑の区画、道と平場からの距離で候補を絞る。|独自生成。植生の実測記録や外部の植物モデルは含まない。|

現実の地形に似た構図を作るための寸法で、採用した数値はすべて造形用の仮定。各地域の測量値、史実の建物位置、実際の季節ごとの降雨量を示すものではない。渓谷と外海のない土地での飲み水は井戸として配置する。井戸から水が得られるかの地下水調査は行っていない。

## 目視比較用の資料

[美術館の公開目録](https://openaccess-api.clevelandart.org/) で下記の各作品の `share_license_status` が CC0 であることを確認した。形と色の参考に別画面で見た。画像はコード、見本、配布データに含めていない。

|目録へのリンク|見た箇所|条件|
|---|---|---|
|[2002.45](https://www.clevelandart.org/art/2002.45)、[2019.61](https://www.clevelandart.org/art/2019.61)|乾燥地の斜光、近い地面と奥の山の色の差|CC0|
|[1954.129](https://www.clevelandart.org/art/1954.129)、[1947.198](https://www.clevelandart.org/art/1947.198)|水面の広がり、遠い対岸の見え方|CC0|
|[1964.420](https://www.clevelandart.org/art/1964.420)、[1934.156](https://www.clevelandart.org/art/1934.156)|積雪した稜線、暗い谷と山麓の明暗|CC0|
|[1923.745](https://www.clevelandart.org/art/1923.745)、[1959.46](https://www.clevelandart.org/art/1959.46)|川の曲がりと岸の重なり|CC0|

## 計算とファイル形式

|資料|用途|
|---|---|
|[SciPy の疎グラフ最短路](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csgraph.dijkstra.html)|路線と路床の勾配制約|
|[SciPy のボロノイ分割](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.Voronoi.html)|土の割れ目|
|[glTF 2.0 仕様](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html)|位置、法線、頂点色、インデックスとカメラの記録|
|[Embree](https://www.embree.org/)|CPUのレイと三角形の交差計算|

これらは実装に用いた仕様とソフトウェアの説明。ライブラリ本体のバイナリや第三者のサンプルシーンは同梱していない。
