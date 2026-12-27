# terrain-v1　14種類の地形生成

[見本のZIP](preview/terrain-v1.zip) ・ [見本GLBと座標一覧](examples/) ・ [資料と条件](SOURCES.md) ・ [検査結果と弱い所](CHECKS.md) ・ [直し方](直し方.md)

地形、道、集落、植生を置く位置を同時に生成する。各タイプは地形の特徴を描くための模式地で、実在の地点の標高や地籍には対応しない。同じ種類と種を使うと同じ地形ができる。木、草、麦は配置用の点だけを書き出し、畑や草地の色は地面に付ける。

## 最初の1枚

このフォルダに移動して実行する。動作確認は Debian 13、Python 3.12。GLBの生成と座標の出力にはCPUと下記のPythonパッケージを使う。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python terrain.py --type judean_desert --km 6 --season spring --hour 17 --seed 4 out.glb
```

`out.glb` と同じ場所に `out.json` ができる。Blender では「ファイル → インポート → glTF 2.0」で GLB を開き、カメラ `Survey` を選んで見る。道路と集落の形、岩、頂点色、水面、方向光が入っている。空、遠景の霞、水面の反射、土の細かな粒は専用の描画コードで足す。GLB単体では表示環境の照明に合わせて露出を調整する。

CPUで同じ構図の画像も作る場合は、C++17、OpenMP、Embree 4 が使える状態にする。Debian の開発パッケージは `build-essential libembree-dev`、動画の書き出しには `ffmpeg` と libx264 を使う。

```sh
make
python terrain.py --type galilee --km 6 --season spring --hour 11 --seed 4 --preview lake.glb
```

この例では `lake.jpg` が追加される。Embree を個別に入れた環境では `make CPPFLAGS=-I/opt/embree/include EMBREE="-L/opt/embree/lib -lembree4"` のように指定する。動画用の同一場面はプロセスごとに1つ扱う。

## 地形の選び方

| `--type` | 見どころ | GLBと配置一覧 |
|---|---|---|
|judean_desert|ユダの荒れ野。層が出た崖、曲がる枯れ谷と支流|[GLB](examples/judean_desert.glb)・[JSON](examples/judean_desert.json)|
|dead_sea|死海の白い塩の帯、浅瀬、対岸の崖|[GLB](examples/dead_sea.glb)・[JSON](examples/dead_sea.json)|
|jericho|エリコ。乾いた山裾と水路沿いの細かな緑の区画|コマンドで生成|
|galilee|ガリラヤ湖と緑の丘、湖へ落ちる斜面|[GLB](examples/galilee.glb)・[JSON](examples/galilee.json)|
|carmel|カルメル山。海に張り出す尾根|コマンドで生成|
|jordan|ヨルダン川の蛇行、河岸と低地の緑|[GLB](examples/jordan.glb)・[JSON](examples/jordan.json)|
|samaria|サマリアの等高線に沿う段々畑|[GLB](examples/samaria.glb)・[JSON](examples/samaria.json)|
|sinai|シナイの赤い岩峰と谷底|[GLB](examples/sinai.glb)・[JSON](examples/sinai.json)|
|nile|エジプトの大きな川幅と帯状の耕地|[GLB](examples/nile.glb)・[JSON](examples/nile.json)|
|babylon|バビロンの平野と直線の水路|コマンドで生成|
|asia_minor|小アジアの入り江と島|コマンドで生成|
|rome|ローマ近郊の波打つ丘と畑|コマンドで生成|
|alps|アルプスの山麓、氷食谷を思わせる谷と雪線|[GLB](examples/alps.glb)・[JSON](examples/alps.json)|
|north_germany|北ドイツの低い平野と湿った草地|コマンドで生成|

- `--km` は正方形の一辺。3〜12kmを想定し、6kmを基準に起伏も拡大縮小する。道と建物は実寸を保つ。海岸では水面だけが地形の外まで延びる。
- `--season` は `spring summer autumn winter` から一つ。地面、作物の色と積雪の境目に効く。`--hour` は6〜18時の範囲で小数も可。日の高さと色を変える。天文暦による日の出の再現は行わない。
- `--seed` は非負の整数。山肌、細かな谷、畑、石、家と植生の配置が変わる。海の側や主稜線のような大きな特徴はタイプで決まる。
- 生成先に同名ファイルがあれば上書きする。見本を残す場合は別名を選ぶ。

## 別の場面で使う

JSONはm単位で、Xが東、Yが北、Zが上。GLBの座標に変換するには `(x, y, z) → (x, z, -y)`。標準の6kmでは東西が−3000〜3000m、南北が−180〜5820m。水面を持つ場所の高さ0はその場所の水位を表す。

|JSONのキー|内容|
|---|---|
|`standing_disk`|半径2mの平場の中心と半径。GLBの空ノード `Stand` が中心。|
|`eye`、`target`|見本のカメラと注視点。|
|`route`|道の中心線を進む順に並べた3座標。起点は `Trailhead`。|
|`well`、`houses`|井戸と各家の地面上の中心。井戸の位置は `Well`。|
|`planting`| `trees`、`grass`、`wheat` ごとに地面上の3座標を収録。麦は株の総数ではなく群生を置く候補点。|
|`drainage`|道を切る前の雨水の集計。格子数、低い隣につながる数、流出端と閉じたくぼみの数、最大集水面積、流下時の最小落差。|

## 見本を作り直す

```sh
make
python gallery.py
python check.py
```

静止画とGLBだけなら `python gallery.py stills`、動画だけなら `python gallery.py video`。両方がそろったら `check.py` がモデルを読み戻し、画像と動画を検査してZIPを作る。追加の仕様検査は Node.js と `gltf-validator` を用意して `node validator.cjs` で行う。
