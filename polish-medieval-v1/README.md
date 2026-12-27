# 回廊と色窓　中世西欧の六景

[見本のZIP](preview/polish-medieval-v1.zip) を展開し、index.html を開く。最初の画面で時代、場所、動作を思い浮かべ、伝わりやすい絵を選ぶ。6組の後に版名と対応を表示する。画像を押すと縦横2倍。「全3回の絵」で18枚を見渡せる。「動き」は回廊と身廊の5秒ずつ、毎秒24枚、無音。回答を保存したり送ったりする機能はない。

|識別子|見どころ|独立したファイル|
|---|---|---|
|cloister|夜の回廊。歩きに合わせて手燭が進み、月光と重なる|[形](models/cloister.glb)・[配置](layouts/cloister.json)|
|scriptorium|冬の朝の写字室。筆先、彩色した頭文字、墨、窓の外の雪|[形](models/scriptorium.glb)・[配置](layouts/scriptorium.json)|
|nave|身廊の石柱、丸窓、色ガラスを通る光の移動|[形](models/nave.glb)・[配置](layouts/nave.json)|
|gate|開いた町の門と旅の杖、肩から提げた鞄|[形](models/gate.glb)・[配置](layouts/gate.json)|
|ward|8床の病室。毛布の上で鉢を差し出す手|[形](models/ward.glb)・[配置](layouts/ward.json)|
|tower|石を運ぶ人と工事中の塔、足場、はしご|[形](models/tower.glb)・[配置](layouts/tower.json)|

## 配置と時間

1単位は1m。JSONとPythonは右がX、奥がY、上がZ。正面は−Y、上から反時計回りに正。GLBは標準のY上に (x,z,−y) で変換した。placement の xyz_m、yaw_deg、scale は部品の配置記録。適用済みなので再適用しない。建物の外殻は原点が基準。患者だけは頭の中心を記録した。nodes から各部品を取り出せる。people は立っている人、resting_people は寝台の人。目と注視点はメートル、レンズは横36mm換算。

動く2景の GLB は5秒、終点を含む121キー。回廊は歩行のメッシュと関節座標、手燭の光源を移動する。身廊の太陽は平行光の回転として収録。GLBだけを開いたときは閲覧ソフトの照明が使われる。色ガラスの透過光、空、明るさの時間変化は付属描画器で見られる。lighting は別の道具で再現するための出力。sun は光源を向く単位ベクトル。歩行の変位は travel_xyz_m、移動する光の絶対位置は candle_xyz_m。付属描画器は同じ値を元の数式から計算する。

## 動かす

Linux、Python 3.12、requirements.txt のパッケージ、C++17 と OpenMP 対応の G++、Make、Embree 4 のヘッダと共有ライブラリを用意する。以下はこのフォルダで実行する。/opt/wheels は手元のパッケージ置場に合わせる。見本とGLBの閲覧だけならビルド不要。

```sh
python -m pip install --no-index --find-links /opt/wheels -r requirements.txt
make
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE
python test_parts.py
python test_motion.py
python test_light.py
python src/render.py --width 1280 --samples 6 --ao 9 --out out/round3
```

Embree を別に置いた場合は `make CPPFLAGS=-I/opt/embree/include EMBREE="-L/opt/embree/lib -lembree4"` として実行時にも共有ライブラリを参照できるようにする。1枚だけ描く場合は最後に識別子を加える。

```python
import parts
s = parts.load("cloister", seconds=3.5)
print(parts.ground(.823, -3.181))
s.render("cloister", 1280, 4, 7).save("night.png")
```

1プロセスで同時に使えるのは最後に読み込んだ1場面。時刻は0～5秒、札の既定は3.5秒。ground は立ち位置付近で高さ0.181mから下の面を探す。上階と家具の上には使えない。

## 再生成

下記の処理は同名の生成物を更新する。作業用の写しで行う。形式照合は Node.js と gltf-validator 2.0.0-dev.3.10、動画は Bash と libx264 有効の FFmpeg が必要。無圧縮の一時ファイルに約1.33GB使う。

```sh
python src/materials.py
python src/build.py
python cards.py
python test_parts.py
python test_motion.py
python test_light.py
node validate.cjs
python src/freeze.py work/stills
python src/build.py --version 1 --root work/v1
python src/build.py --version 2 --root work/v2
python src/render.py --root work/v1 --width 1280 --samples 3 --ao 5 --out out/round1
python src/render.py --root work/v2 --width 1280 --samples 4 --ao 7 --out out/round2
python src/render.py --width 1280 --samples 6 --ao 9 --out out/round3
bash movies.sh cloister nave
mkdir -p results
cp out/*.json results/
python pack.py
```

見本の1回目と2回目は各時点の画像。旧版指定では当時の構成を再現するが、形の不具合を直した共通処理も使うため、細部とバイト列は異なることがある。

[検査と残る点](検査.md)　[三回の比較](比較.md)　[資料と利用条件](資料.md)　[直し方](直し方.md)　[MIT](LICENSE)
