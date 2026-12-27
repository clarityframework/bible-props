# 由来と条件

原部品の固定版とファイルは [使った部品.csv](使った部品.csv) に記載。すべて同じプロジェクトのコード生成品で MIT。全5枝の説明と条件を読み、手元の GLB とコードを直接利用した。下の比率は、写っている地物を構成する元の形の有無で数えた。外部の写真や画像生成サービスの出力は材料にしていない。

|入力|使用箇所と変更|条件|
|---|---|---|
|[四筋の流れ](https://github.com/proofgauge/terramesh/tree/eb5bb83ff1e1b5bc2f8704ecc57bf778072cbd8c/eden-v1)|valley、crowns、distance を GLB の頂点・面・色から読んだ。水面、地面、52本の木、石、草、実、細い枝と蛇。trees.csv で各幹と梢を対応させた。地形の変形、草の移植、実の取り付け、地面の底面追加、再分割。motion.py を動画検査に利用|MIT|
|[オリーブの園](https://github.com/proofgauge/terramesh/tree/e41f8863e3778bf11b9788e8c8617ffaf5c170ab/olive-grove-v4)|grove.glb から5〜12番の木、落ち葉と草、根元の石、床をワールド変換込みで抽出。葉の裏の色は同じ面を両側から描くときに計算。搾り場、扉、塀と道具は外した|MIT|
|[自然景観](https://github.com/proofgauge/terramesh/tree/aea735271c5dd79aa23b8cdad3e5021471e4c89a/creation-views-v1)|light.hpp と math3.hpp の空・雲、数値関数とカメラ。使わない造形関数を整理。星表は不使用|MIT|
|[光の筋](https://github.com/proofgauge/propmesh/tree/f114afb1cb42be247ac35564344cf2139419e029/air-and-light-v1)|air.cpp の高さに沿う光学的厚さの積分と揺らぎ。屋外用に高さを調整し、開口の代わりに実際の枝で遮蔽を計算|MIT|
|[移動する光](https://github.com/proofgauge/propmesh/tree/d09c1d90ea3ee9e183778884b95d6bd41134f1a6/moving-light-v2)|src/track.py の夜明けの色と光が届く順を呼び出す。カメラに合わせ前線の位置・幅を m で変換。実際の緯度・日付の再現ではない|MIT|
|[動画検査](https://github.com/clarityframework/bible-props/commit/696a43ac2ef94e5a8fb99c8de9d3cd0c20aed476)|補助の frames.py と validate.cjs を再利用。前者の解像度を変更|MIT|

川と二本の木では既存の3ファイルから地物を100%取得。道でも手前8本、奥14本、草、地面、石の全群が既存の3ファイルから来ている。新しい可視物の種類は各0。底と側面は元の土を閉じるための面。光、反射、空気は物の数に含めていない。人物は登場せず、検査用の寸法人形は納品モデルに含めていない。

## 実景との比較

[Poly Haven の CC0 条件](https://polyhaven.com/license) を先に確認。HDR の実写記録から水面、岩肌、道の草の密度を観察した。比較時だけ表示用に露出を調整し、写真の画素や環境光は取り込んでいない。

- [Lakeside Dawn](https://polyhaven.com/a/lakeside_dawn) の青みの残る水と空の映り込み
- [Monbachtal Riverbank](https://polyhaven.com/a/monbachtal_riverbank) の岩、土、根元の日なたと日陰
- [Lush Dirt Path](https://polyhaven.com/a/lush_dirt_path) の道の縁の草丈と奥への抜け

これらは地理や年代の資料ではない。川の分岐数以外の位置、寸法、樹種の役割、光の向き、撮影位置、木の間隔、草の量は演出用に選んだ。寸法は元の形状と配置表で定義し、新たな史実の数値を仮定していない。

## 開発と確認に使ったもの

Python は PSF、NumPy と SciPy は BSD、Pillow は HPND 系、Embree 4・OpenCV・glTF Validator は Apache-2.0、Node.js は MIT。GCC と Make は GPL、libgomp には GCC Runtime Library Exception がある。FFmpeg は構成により LGPL/GPL。今回の libx264 有効版と x264 は GPL。ライブラリ、バイナリ、確認用の外部写真は同梱していない。
