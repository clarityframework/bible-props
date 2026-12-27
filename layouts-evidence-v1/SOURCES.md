# 出どころと使用条件

[15個の入力ファイル](inputs.csv)は配布元の許諾により本構図に組み込み、加工した。条件の異なる元データを別目的へ一括で再許諾するものではない。新しい構図とコードは [MIT](LICENSE)。

|使用箇所|由来と変更|
|---|---|
|壺、皿、灯、匙、分銅など|[暮らしの道具](https://github.com/proofgauge/propmesh/tree/3246449f5a46a5837a1b1e1c2e9d44b4b097c24d)。釉薬と土の層をつないだまま皿の口を欠き、履物の踵と先を減らした|
|開いた本と手紙|[筆記具](https://github.com/proofgauge/propmesh/tree/16e279bd42416f567bf3c9f1a78f60ba1e7a7bb8)。元のGLBにある文字と表面を保持。元の資料にある [ギリシャ語本文](https://ebible.org/details.php?id=grcbrent) と [ラテン語本文](https://ebible.org/details.php?id=latVUC) は公有|
|印章、押し跡、銀貨|[接写用の道具](https://github.com/proofgauge/propmesh/tree/b7a98f14f67ccfdf833ec439195d7977643c84a8)。頂点を減らし、押し跡は赤土の色に変えた。貨幣の額面の同定には使えない|
|座標変換、光線、GLB出力|[静止画の組み立て](https://github.com/clarityframework/bible-props/tree/fa511435f4b5e06a87d9ba4802f5f7132a33409e) の MIT コードから変更。窓・桟の投影、紙や土の陰影を追加|
|その他の形と文字|src/models.py と src/ink.py の数式と線で生成。比較用の写本片、地図、碑文、数の表は識別の試料。印の割れ、掘り口の土、冠の形も推定|
|構図|[メトロポリタン美術館の Open Access](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) の CC0 公開写真と絵を目視で比較。[題、作品番号、構図ごとの観察](参考.csv)。画像は転用せず収録もしていない|

Python は PSF、NumPy と SciPy は BSD-3-Clause、Pillow は HPND、GCC と OpenMP は GPL と実行時例外、Embree 4 は Apache-2.0。再変換に使う fast-simplification は MIT。組版の Playwright は Apache-2.0、Chromium は BSD 系、Noto は OFL 1.1。目視と検査の ImageMagick は ImageMagick License、glTF Validator と OpenCV は Apache-2.0、Numba は BSD-2-Clause。実行ファイルとフォントは同梱しない。
