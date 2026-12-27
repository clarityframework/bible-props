# 資料と実装の区別

2026-12-27 照合。外部の画像、モデル、録画、物語の文章は作品データに含めていない。寸法、視点、色、素材、折り方、道の曲がり方、手の位置は下記の根拠がある部分を除き造形上の選択（ours）。発掘地点の復元ではない。

|手がかり|採用した事実と推定|
|---|---|
|Mk 16.1–4、Lk 24.1–3|香料を運ぶ人、朝早い時間と動いた石。容器の数、運び方、植生と空の色は推定|
|Jn 20.5–7、19|亜麻布と別に置かれた頭用の小布、戸を閉じた室内。布の寸法と折り数、室内にいる人の数と座る位置は推定|
|Jn 21.9|炭火、魚、パン。魚種、調理用の枝、パンの切れ目と岸の人数は推定|
|Mt 27.60–66|塞いだ石、封と番。円盤は少数例。[閉塞石の調査](https://www.biblicalarchaeology.org/?p=38338) を参照。封の紋様、ひもの留め方と装備の細部は推定|

## 形と光の比較

[公開条件](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) の Public Domain / CC0 に該当する館蔵品写真だけを比較に使った。写真は形状やテクスチャに使わない。

|資料番号|観察箇所|
|---|---|
|[242009](https://www.metmuseum.org/art/collection/search/242009)、[250705](https://www.metmuseum.org/art/collection/search/250705)|頭を覆う布と肩で折れる外衣。縦のひだと肩の斜めのたるみ|
|[248141](https://www.metmuseum.org/art/collection/search/248141)|腰掛けの上に広がる布、膝と手首の位置。着衣姿勢の参考|
|[241498](https://www.metmuseum.org/art/collection/search/241498)、[250118](https://www.metmuseum.org/art/collection/search/250118)、[250112](https://www.metmuseum.org/art/collection/search/250112)|約10 cm の油灯、双耳杯の縁と水差しの重心。三点とも形の傾向を参考にした|

## 元の設計との関係

|参照先|使った内容|
|---|---|
|[道・岩室・岸](https://github.com/clarityframework/bible-props/tree/88ecffdb68f206b7b8ef40e4e00c711a01635f3a/easter-morning-v1)|歩く人数、遠近、光の方向を見比べた。位置と形状は作り直した|
|[入口寸法](https://github.com/clarityframework/bible-props/tree/c019b08122e2d67045c254c68fd499ed741b63ed)|開口0.63×1.30 m、石の直径1.50 m、厚さ0.30 m。敷居中心は両方の座標系で共通|
|[戸と石の部品](https://github.com/clarityframework/bible-props/tree/dd0f76cfbb1460df959ec06b0cbb664193636f0c/holy-saturday-v1)|形状基礎 mesh.py、stone.py、表示の基礎 view.py、sun.cpp、Makefile を同じプロジェクトの MIT 版から継承。水面、織り、炭、太陽、配置、干渉検査は本版で追加・変更|
|[薄布](https://github.com/proofgauge/morphstage/tree/758cb4543126823436efb4032f743debe4ebf948/linen-v2)、[衣](https://github.com/proofgauge/morphstage/tree/86ccac07b4f048a5a5e0c76da66a06301f09e190/robe-1c-v6)、[姿勢](https://github.com/proofgauge/morphstage/tree/94acdb0a1a26249dee9663269b0b294f056fb095/motion-people-v4)|反物と小布の区別、頭布と上掛けの重なり、歩く人の身長約1.63 m、基準身長1.7 mと接地の計り方を参照。静止した衣と人体は手続き生成。元の体や動作記録は収録しない|
|[変化量の測定](https://github.com/proofgauge/terramesh/tree/eb5bb83ff1e1b5bc2f8704ecc57bf778072cbd8c/eden-v1)|MIT の motion.py の差分測定を flicker.py に継承。復号したグレーのフレーム列を入力にした|

## 道具

実行環境のパッケージを使う。外部のプログラムは配布しない。[Embree 4](https://github.com/RenderKit/embree/blob/master/LICENSE.txt) は Apache-2.0。

| 使用箇所 | 道具と条件 |
|---|---|
| 生成・読み戻し | [Python](https://docs.python.org/3/license.html) は PSF、[NumPy](https://numpy.org/doc/stable/license.html) と [SciPy](https://github.com/scipy/scipy/blob/main/LICENSE.txt) は修正BSD系、[Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) は HPND |
| コンパイル | [GCC](https://gcc.gnu.org/onlinedocs/libstdc++/manual/license.html) は GPLv3 系、標準ライブラリにはランタイム例外。[GNU Make](https://www.gnu.org/software/make/) は GPLv3 以降 |
| 動画 | [FFmpeg と ffprobe](https://ffmpeg.org/legal.html) は構成に応じて LGPL または GPL。ここでは GPL 構成で [x264](https://www.videolan.org/developers/x264.html) を利用。H.264 の利用条件は配布先で確認する |
| 別系統の検査 | [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) は Apache-2.0、[Node.js](https://github.com/nodejs/node/blob/main/LICENSE) は MIT と同梱物の各条件、[Blender](https://www.blender.org/about/license/) は GPL。いずれも検査時のみ |
