# 園の岩窟墓と石灰岩の丘

[確認用の静止画と動画](preview/garden-tomb.zip) を展開して index.html を開く。オフラインで動作する。すべての画像と形状はコードで生成した。

## 3Dで使う

glTF 2.0 を読めるソフトに scenes/garden.glb と scenes/chamber.glb を順に読み込む。自動中心合わせ、床への吸着、正規化を切り、両方とも原点、倍率1、追加回転なしで重ねる。前者が庭・入口通路・円盤、後者が室内と右の棚を持つ。scenes/hill.glb は別のシーンに読み込む。GLB単体に色と接線空間の法線画像を埋め込んだ。textures/ に取り出した同じ画像も置いた。base は sRGB、normal は非カラー、タイルは繰り返し。

座標はメートル。glTFの X 正が東、Y 正が上、Z 負が北。敷居中央が原点。室内に向かって X 負へ進むと、右手の Z 負側に棚がある。positions.json の anchors は足元と正面方向。床の三角形から高さを拾った。inspect は開いている時のみ。図の比較人形は足首まで0.070、すね0.422、腿0.419、腰から肩0.507、肩から頭頂0.282 mで合計1.700 m。かがんだ頭頂は約1.23 m。比較人形はデータに含めていない。

### 円盤

garden の Wheel ノードは円盤中心を原点とし、親のスケールは1。軸は X。次の表は他のノードを固定したまま使うローカル値。半分は移動距離の中点を指す。

| 状態 | X (m) | Y (m) | Z (m) | X軸回転 (rad) |
|---|---:|---:|---:|---:|
| 開 | 0.1505 | 0.650 | 1.360 | 0 |
| 半分 | 0.1505 | 0.650 | 0.680 | −0.906666667 |
| 閉 | 0.1505 | 0.650 | 0 | −1.813333333 |

回転角は (Z − 1.36) / 0.75。開口の半対角は0.7223 mで、面取り前の平らな部分の半径0.727 mに収まる。初期状態は開。Close または Dawn を一つだけ選んでループを切って再生する。どちらも4秒、毎秒24コマ。0から95コマ目を出力し、終端の4.0秒にも最終値を保持する。Close は全開から閉まで、Dawn は Z 0.246 m の半開きから全開まで。光は別に設定する。

### 光とカメラ

views.json は各見本のカメラの位置、注視点、水平画角、太陽に向かう単位ベクトル、相対光量、露出、円盤の Z を持つ。動画の配列は0始まりで毎コマ1件。上下は Y、画面比16対9。太陽光を進行方向で指定する場合は sun を反転する。GLB にライトを固定していない。平行光に影を設定し、空からの環境光を加える。室内の漏光を避けるため点光源以外の一様な環境光は抑える。灯だけを使う時は positions.json の oil_light に暖色の点光源を1つ置く。他の光では Lamp、Oil、Wick、Flame を非表示にする。

| 見本 | 条件 |
|---|---|
| evening / noon / sunrise | 春、北緯31.8度の想定。17時30分の西日、翌日の白い散乱光、東から高度5.8度の光。庭とカメラの座標は固定。 |
| lamp / closed / morning | 小さな灯、閉じた状態、開いた朝。3枚は同じカメラ。 |
| 0900 / 1200 / dim / 1500 / 1720 | 丘の9時、正午、暗い昼、15時、17時20分。高度は40、64、64、40、10.1度。 |
| close / dawn | 閉じる時の減光、夜明けの光の移動。夜明けは高度0.55度から8.80度へ、方位角は北基準で84.55度から真東へ。 |

時刻は春の近似で、特定の日付の天文計算ではない。天空、拡散反射、照度の近似は src/light.cpp にまとめた。GLB の移動と回転を他のソフトで再生しても照明や色変換は自動的には移らない。

## 再生成

Linux、Python 3.12、NumPy、Pillow、SciPy、C++17、OpenMP、Embree 4 の開発ヘッダーと共有ライブラリ、FFmpeg と ffprobe（libx264 対応）を用いた。以下はリポジトリのルートで実行する。配布済みの GLB から描く場合は植物の取得や形状の再生成は不要。

~~~sh
python -m pip install -r requirements.txt
sh compile.sh
export OMP_NUM_THREADS=4
python src/study.py test
python src/study.py stills
python src/study.py movies
python src/check.py --movies
python src/guide.py
python src/package.py
~~~

test の結果は work/trial、納品解像度の出力は work/show。形状自体も再生成する場合は先に次を実行する。植物の生成器は [資料一覧](SOURCES.md) の版を使う。

~~~sh
git clone --depth 1 -b delivery-plants-v1 https://github.com/proofgauge/terramesh.git ../plants
python src/surface.py
PLANTS=../plants python src/build.py
python src/check.py
~~~

室内と庭の境界、遠景、光の制約は [見本の範囲](LIMITS.md) を参照。
