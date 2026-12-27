# 資料と使用条件

|対象|出どころと条件|反映した値・範囲|
|---|---|---|
|寝室・台所・家具・霜・材質・GLB生成|同じリポジトリの [modern-home-v1](https://github.com/clarityframework/bible-props/tree/1bdeeee1f9b7db6b82a4174e1786324c2f03308c) の数式とコードを複製して拡張|高さ2.64m、寝台1.484×2.151m、流し側の作業面約0.92m。寝室の外光は方向 (−1, 0.213, 0.516)、色 (1, 1.26, 1.64)。夜の環境色 (0.089, 0.121, 0.172)、朝 (0.419, 0.509, 0.632)。電話の色 (0.477, 0.713, 1)。暖色の基本灯は出力1.741、半径0.294m。|
|車と外灯|同じリポジトリの [night-carpark-v1](https://github.com/clarityframework/bible-props/tree/1d729580add65cc61d89b94034a395e8f6b5c381) から車の生成式を `cabmesh.py`、`vehicle.py` に複製して接続|運転席中心Xは約−0.383m、フロントガラスは元の曲面を使用。夜の環境色 (0.064, 0.083, 0.131)、青白い外灯は85、入口は25の出力。灯数、距離、室内の補助光と露出は車内向けに調整。|
|光の交差計算と検査|同じリポジトリの [seven-century-rest-v1](https://github.com/clarityframework/bible-props/tree/a316cf5777ec4040454a346437ffdb25159d5084) から描画・接地検査のコードを複製して拡張|水面、鏡面、結露、顔と手の画素識別、運転姿勢の検査を追加。|
|戸|[米国のアクセシビリティ基準](https://www.ada.gov/law-and-regs/design-standards/2010-stds/) 404.2.3 と307.4、寸法のみ参照|有効幅32インチ以上、高さ80インチを目安とし、扉本体は36×80インチ、厚さ44mm。開口の目安は870.4mm。住宅一般への適合証明や可動試験ではない。|
|窓|[米国の標準寸法一覧](https://www.thisoldhouse.com/windows/standard-window-sizes) の上下窓2840、数値だけ参照|周辺住宅や待合の窓は幅32×高さ48インチ、0.8128×1.2192m。既存の寝室と台所の連窓は元の位置・寸法を維持。|
|差し込み|[T5320-W 仕様表](https://leviton.com/products/t5320-w) と [80703-W](https://leviton.com/products/80703-w) の形式のみ参照|NEMA 5-15Rの接地極、縦長の2極を上下二口に配置。化粧板は作画値69.85×114.3mm。製品の図面、写真、ロゴなし。|
|車道|[市街地の車線幅](https://nacto.org/publication/urban-street-design-guide/street-design-elements/lane-width/) の推奨値、寸法だけ参照|片側10フィート、往復2車線で6.096m。|
|見比べ|美術館の公開作品 [1915.682](https://www.clevelandart.org/art/1915.682)、[1971.1](https://www.clevelandart.org/art/1971.1)、[1965.233](https://www.clevelandart.org/art/1965.233)。各公開データの権利欄はCC0|暗い室内の光量差、教会の柱と窓、夕空の色を目視比較。画像の取り込みなし。|
|その他の形状、布、ガラス、水、地面|このフォルダのコード、固定乱数、数式で生成|外部の画像、3Dモデル、音、実測記録は使用していない。|

同じリポジトリのコードには元の利用条件が引き続き適用される。新たな再配布許諾は設定していない。参照先からは数値・規格を確認し、文章や図版は収録していない。計算には [Embree 4](https://github.com/RenderKit/embree)（Apache 2.0）、NumPy、SciPy、Pillow、形式検査には [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) を別途導入して使う。実行ファイルは含まない。
