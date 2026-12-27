# 地層と山道

[地形ごとの根拠と限界](notes/fieldstone.md) ・ [調整方法](直し方.md) ・ [画像と動画](preview/mountains-rocks-v1.zip) ・ [検査の記録](checks.json)

## 置く

`assets/<岩種>/` から GLB を選び、倍率 1、位置と回転は元のままで読み込む。Y 上、メートル。色と接線空間の法線を格納。金属度 0、粗さ 0.847。光は別に当てる。法線は非カラーで読む。物体ごとに原点へ移動すると組めなくなる。

|キー|目印|使い分け|
|---|---|---|
|chalk|荒れ野の淡い石灰岩|薄い水平の段と軟らかい層の窪み|
|basalt|湖の北の玄武岩|縦の割れと気泡の穴|
|granite|赤い花こう岩|淡い結晶と斜交する割れ|
|alpine|高山の岩|斜めの岩板、緑の草地、雪|

|ファイル名|範囲|三角形数 / 個|
|---|---|---:|
|hand|幅 0.152 m、単体で使用|12,288|
|outcrop|正面の岩、高さ 1.68〜1.84 m|82,668|
|seat|平らな天端、座面高 0.445 m|12,288|
|trail|幅 54 m、道と前斜面|83,496|
|talus|斜面の転石 336 個を一括|88,128|
|cliff|幅 48 m の切り立った崖|119,424|
|range|幅 3,840 m の山なみ|29,760|

一式は hand 以外の 6 個。手石は単独で原点に置く。距離でモデルを切り替えない。近景と中景は同じ 6 個を別のカメラから撮る。遠景写真では山のみを使う。崖と山は背景面で、裏に回り込む用途や崖の縁から山までの連続した歩行には向かない。

## コードで呼ぶ

このフォルダをカレントにする。動作確認は Linux x86-64、Python 3.13、NumPy 2.5.5、SciPy 1.18.1、Pillow 13。既製ファイルの読み出し、配置と検査だけならネイティブのビルドは不要。ここからは **X 東、Y 北、Z 上** の m 単位。GLB 座標に渡すときは (x,z,−y)。方位 0° は東、90° は北。

```python
from parts import load, ground, path, BENCH
site = load(kind='chalk', name='site')
x, y, yaw = path(1.5)
z = float(ground(x, y, 'chalk'))
print(x, y, z, yaw, BENCH)
```

`load` は各メッシュの (名前, 頂点配列, 三角形配列, RGB, 法線画像, 補足辞書) のタプルを返す。頂点の列は位置 3、法線 3、接線 3、UV 2、画像番号 1。`path(x)` の範囲は −9〜9 m。腰掛けは (−2.21, −0.04, 0.445) で南向き。足下を含む場面には site を選ぶ。札は単体 28 枚と一式 4 枚。札の sun は昼の被写体から光源への単位方向。

## 組み直す

描画・生成用に C++17、OpenMP、Embree 4 のヘッダと共有ライブラリがある環境を使う。必要なら `make CPPFLAGS=-I/path/to/include EMBREE=-lembree4` と指定。画像と動画は本体の実行に不要。

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
make
python build.py
python audit.py --write
python audit.py
python bench.py
python preview.py gallery
python preview.py chalk alpine
for k in chalk alpine
do
  ffmpeg -v error -framerate 24 -i out/$k/%03d.png -c:v libx264 -crf 18 -pix_fmt yuv420p -an -movflags +faststart out/$k.mp4
done
```

`build.py granite` で一種のみ更新できる。生成、札の再発行、検査はそれぞれ別のプロセスで行う。ファイルを上書きするので変更前の成果を残す場合は作業用コピーで実行。FFmpeg は PNG を動画にまとめる時だけ使う。外部から取得した GLB 用の汎用検証器ではない。自作ファイルで使用する。

```python
from parts import load
from view import World, views
w = World(load("granite"))
w.draw(views("granite")["middle"], "dusk", 1920, rays=10).save("out/demo.jpg", quality=92)
```

光は morning、day、dusk、night（月光）。`views` のキーは near、middle、far と、手石単体に対する hand。焦点距離は幅 36 mm の画面を基準とする。青い遠霞、空、影は描画時のみ加わる。
