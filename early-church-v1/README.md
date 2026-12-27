# 古代末期の六つの場所

![木組みの身廊と曲面モザイク](preview/03b.jpg)

[全39枚と判別用ページ](preview/early-church-v1.zip) ・ [検査結果](CHECKS.md) ・ [寸法と出典](SOURCES.md) ・ [直し方](直し方.md)

## 立体を開く

各GLBは独立して使える。Blenderでは「ファイル → インポート → glTF 2.0」から選ぶ。1単位が1m。頂点色、法線画像、色画像、灯の位置と発光する芯を内蔵した。空と太陽は別に設定する。室内をすぐ見たい場合は下のカメラ付き書き出しを使う。

|GLB|構成|画像の番号|
|---|---|---|
|[Gallery](models/Gallery.glb)|地上の墓域、19段、横穴の通路と壁画室|01a～d、l1、z1、z1b、z1c|
|[House](models/House.glb)|中庭、集会室、水槽と星の天井、通り|02a～d、l2、z2|
|[Basilica](models/Basilica.glb)|正面、身廊、側廊、高窓と後陣。「FIAT LVX」は創世記1章3節|03a～d、z3、z3b|
|[Domus](models/Domus.glb)|周柱式の庭、書見室、表通り|04a～c、l3、z4|
|[Civic](models/Civic.glb)|競技場と周回廊、裁判の高座と外観、牢の内と外|05a～f、z5、z5b|
|[Cell](models/Cell.glb)|荒れ野の小屋と洞窟の内と外、かご、石の灯台|06a～d、z6、z6b|

ZIPを展開すると `l1.jpg` ～ `l3.jpg` は灯の場面、`z` で始まる11枚は接写。残りは各所の内外観。初めて見る人には先に `compare.html` を開いてもらう。地下の墓・家・大きな会堂を画像だけで選ぶ全6問で、順番は毎回変わる。外部通信、回答の保存は行わない。

## カメラと照明を付ける

このREADMEのあるフォルダで実行する。標準のPython 3だけで動く。空白で区切って上の番号を複数指定できる。出力は `out/03b.glb` など。

```sh
python3 src/export.py 01b 02c 03b 04b 05a 06d l1 l2 l3
```

ビューアで「カメラ」を選択し、縦横比を16対9にする。照明には `KHR_lights_punctual`、芯の光には `KHR_materials_emissive_strength` を使用。明るさは相対値。環境光と空の色はシーンの `extras` に記録する。影と反射、間接光、色変換は読み込み側の設定でも変わる。

各GLBと同名のJSONに `routes` と `lamps` がある。経路は足元の点列で、階段の途中は踏み面に合わせる。JSON、Python内、BlenderではZが上。glTFに直接渡す場合は (x, y, z) を (x, z, −y) に直す。

## 形から再生成する

Python 3.12.14、NumPy 2.3.5、SciPy 1.17.0、Pillow 13.0.0で確認。保存済みの画像とGLBを再生成すると同名ファイルを置き換える。変更したファイルがあれば先に複製しておく。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python src/materials.py
python src/art.py
python src/build.py
```

例えば `python src/build.py House` で1棟だけ再作成できる。既にあるGLBを描画するだけなら上の3つの生成コマンドは省ける。

## 同じ画角で描画する

Linux、C++17、OpenMP、Embree 4のヘッダーと共有ライブラリが必要。Debian系では `g++`、`make`、バージョン4の `libembree-dev` を用意する。別の場所に入れた場合は `make CPPFLAGS=-I/opt/embree/include EMBREE="-L/opt/embree/lib -lembree4"` のように指定する。

```sh
make
python src/check.py
python src/render.py --width 800 --samples 2 --ao 4 02c 03b l1
python src/render.py
python src/preview.py
```

番号なしの描画は全39枚を `out/` に出す。画質は横1600、縦900、1画素4試料、環境方向6本。パッケージ作成時に寸法、灯の暗部、容量、展開した各画像の一致を検査する。

形式検証はNode.jsとglTF Validatorで実施できる。

```sh
npm install --no-save --package-lock=false gltf-validator@2.0.0-dev.3.10
node validate.cjs
node validate.cjs out
```
