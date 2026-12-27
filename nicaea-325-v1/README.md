# ニケア　325年の長堂と湖畔

[写真と比較の ZIP](preview/nicaea-325-v1.zip) を展開し、初見で見分けるには **compare.html** を先に開く。通常は **index.html** で場所と時刻を選ぶ。左右キーで移動し、画像を押すとその位置を原寸の2倍で確認できる。全18枚は1920×1080。通信は不要。

|セット|GLB|席|立ち位置|主な被写体|
|---|---|---:|---:|---|
|aula|[7.02 MB](models/aula.glb)|241|8|両側の長椅子、奥の金の小椅子、高窓、朝・昼・夕|
|shore|[16.53 MB](models/shore.glb)|0|6|湖岸、庭、宮殿の外壁、街門、街道、荷袋|
|lodging|[5.26 MB](models/lodging.glb)|1|3|司教の寝台、荷、櫃、灯火|
|scribe|[8.65 MB](models/scribe.glb)|1|3|ろう板、鉄筆、羊皮紙、清書と訂正|

『大帝伝』に従う範囲と造形上の想定、出席者数の異伝、時代を取り違えないための照合表は [資料](資料.md) にまとめた。[服の手引き](服の手引き.md)、[325年の本文](greek/325.txt)、[381年の本文](greek/381.txt)、[弱い所](弱い所.md) も参照。

## 配置

GLB は1つずつ読み込む。単位は m。外観と内観は別の空間。埋め込みのベース色と法線、頂点色を読む。独自の照明は別途指定する。コード、札、表の座標は東が X、北が Y、高さが Z。glTF への変換は (x, z, -y)。方位は北0°から東へ正。レンズは幅36 mm、画角16対9。朝と昼は札の day に属し、詳細は scenes の各視点の末尾から2番目に記した。0が朝、1が昼、2が夕。札の sun は昼の光源方向。world の bible は同梱部品の古代区分で、対象年代は325年に限る。

[座席一覧](checks/seats.csv) の先頭240席は木の長椅子。両側に3列ずつ、1列10脚、1脚4席。座面は絶対高0.44 m、間隔0.68 m。241席目が低い金の小椅子。末尾の2席は個室で使う。[立ち位置](checks/stands.csv) には床面も載せた。各 `nicaea-*.part.json` が呼び出し方法を含む。

## オフラインの再現環境

実物を見るだけなら GLB または ZIP で足りる。作り直すには Linux x86-64、Python 3.12 と [依存3種](requirements.txt)、C++17、OpenMP、Embree 4 のヘッダーと libembree4.so.4、検査に Node.js・gltf-validator 2.0.0-dev.3.10・unzip をローカルに用意する。ヘッダーが標準パス外なら CPLUS_INCLUDE_PATH、Node パッケージは NODE_PATH を設定する。wheel が手元にある場合は `python3 -m pip install --no-index --find-links /path/to/wheels -r requirements.txt`。鍵は不要。このフォルダで実行する。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
sh compile.sh
python3 - <<'PY'
from lake import make
place = make("aula")
print(place["files"], place["seat"][0], place["ground"](0, 0))
PY
```

`make` は同時に1セットを有効にする。ground は現在の場所の床面専用。低い段差も拾うので、自由位置に変更する場合は再検査する。次は画像とGLBを含む一式の再生成手順。

```sh
set -e
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
sh compile.sh
python3 src/surface.py
python3 src/fabric.py
python3 src/ink.py
python3 lake.py
node validate.cjs
python3 render.py
python3 verify.py
python3 pack.py
node gallery_test.cjs
```

## 検査

- [4モデルの容量とハッシュ](checks/models.csv) ／ [glTF のエラー・警告は全て0](checks/validation.csv)。60脚の座板は一つのメッシュを節点から参照。
- 各札を読み、指定関数を呼び、身長1.70 mの検査人形を配置。着席時は膝と股関節を曲げ、靴底の30点、身体の上方、座面の支持6点を実際の三角形に対して検査した。床との最大差は座位2.0 mm、立位7.0 mm。座面と支持点の最大差は0.335 mm。
- [全18画角](checks/views.csv) の中心線で、注視点までの壁などの遮りは0。3時刻の同一画角から小椅子と両脇の奥の柱を投影して [明るさ](checks/rear.csv) を計った。9領域の平均は45.93～81.56、階調幅は各14超。0～255の表示値で測り、物理照度には換算しない。
- ZIP は展開テストを通し、Node 上でボタン、画像参照、左右の反転を検査する。第三者の回答は集めていない。

調整は [直し方](直し方.md) を参照。新規部分の許諾は [LICENSE](LICENSE)。比較用の既存画像と依存物については [資料](資料.md) の区分を適用する。
