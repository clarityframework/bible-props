# 火の流れと雲の光を描く六景　第二版

座と光、六翼、四面、海から立つ四獣、開く戸、室内の使いを組み替えるための立体部品。絵の下絵や外部テクスチャは使っていない。典拠と造形上の解釈は「文と形.md」に収めた。

## 版の違い

- `river1` と `throne1` では五筋の火が八段を下り、火の輪の間から水面に赤い反射が伸びる。座の上には光だけを置いた。
- `emerge2` では波の向こうに肩が出る。逆光で濡れた毛束を拾い、`bear2` では犬歯の奥に三本の肋骨を横に渡した。
- `backlit1` では白衣の上の輪郭を光に溶かし、裾を半透明にした。室内の柱をつなぐ既存の建築アーチは残る。
- `seraph1` は顔と足を二対で覆う。`faces1` と `faces2` は一つの頭の反対側を見せる。内輪を傾け、両輪に瞳を置いた。`stars1` は球と細い尾を使う。

## 最初に見る

`preview/visions-v2.zip` を展開し、題を伏せて見る場合は先に `index.html` を開く。ネット接続は不要。十二枚の表示順を毎回変え、入力を終えるまで題を出さない。評点と回答が残るのはその画面だけ。ローカルファイルを開けない場合は展開先で `python -m http.server 8024 --bind 127.0.0.1` を起動し、同じ端末の [ローカル画面](http://127.0.0.1:8024/) で開く。終了は Ctrl+C。通常の鑑賞では以下の動画と静止画を直接開ける。静止画の末尾 1 と 2 が一組。旧版は `before/`、新版は展開先の直下。前後48組が同名で対応する。遠景の六翼・四面、四獣の寄りなど、一部は構図を変えた。画角の違いは両階層の `views.csv` で照合できる。新版24題の各2視点と時刻は `views.csv` に記録した。

| 部品 | GLB | 動画 | 静止画の組 |
|---|---|---|---|
| 白衣の使い・入退場 | visit | visit.mp4 | room, appear, depart, messenger, backlit, feather |
| 座・七つの灯・火と水 | court | court.mp4 | throne, gold, lamps, glass, river |
| 海から現れる四体 | deep | deep.mp4 | sea, emerge, lion, bear, leopard, iron |
| 戸・雲・落ちる星 | doors | doors.mp4 | gate, cloud, stars |
| 六翼 | six | 静止モデル | seraph, veil |
| 四面 | four | 静止モデル | creature, faces |

各動画は無音、896×504、24コマ毎秒、各6秒。JPEG は1152×648。背中を向けた人物の足裏から頭頂は1.700 m。座の中央の光に人物は置いていない。人の比較対象を消すにはレンダー時に `World("court", omit_witness=True)` を使う。

## 再現する

GLBだけを見る場合は `models/` から開く。Yが上、長さはメートル。動く四場面には標準の `Passage` を収録。0〜6秒の145個の時刻を線形補間する。最初にアニメーションを再生しないビューアでも構成を見られるよう、動くノードの初期姿勢には3秒の値を置いた。背景の空、海の時間変形、反射、火の流れ、室内での透明度、光源と影の計算は専用描画で再現する。汎用ビューアではこれらに差が出る。

再生成はこのディレクトリで行う。動作確認は Debian 系 Linux x86-64、Python 3.12、GCC 14、Embree 4 のヘッダと共有ライブラリ、FFmpeg 7.1（libx264 と ffprobe）、Node 24。別途必要なら OS のパッケージ管理で g++、libembree-dev（4系）、ffmpeg、python3-venv、nodejs、npm を用意する。再梱包に Git と unzip を使う。ZIPを展開した場合は、その中の before を work/before に置けば取得は不要。作業用に約1.5 GBの空きを確保する。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
npm install --no-save --ignore-scripts gltf-validator@2.0.0-dev.3.10
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
sh compile.sh
python build.py
node validate.cjs
python check_models.py
python cards.py
python light_test.py
python compare.py
python measure.py
python render.py
python shoot.py
python movie.py
python check_movie.py
python check_movie.py --raw
# 同名の旧画像を取り出してから再梱包する
git fetch --depth 1 https://github.com/clarityframework/bible-props.git 1fe6a9e9fe4caecfe4d271a1a94b450f01d35498
git show FETCH_HEAD:visions-v1/preview/visions.zip > work/previous.zip
unzip -qo work/previous.zip -d work/before
python pack.py
```

`render.py` の試し撮りは `work/`、本番は `work/review/` に出る。短い確認なら `python render.py four six`、動画一本なら `python movie.py doors` とする。検査は Python の最適化を無効にした通常の実行で行う。検査値の再生成には全四本をそろえて `python check_movie.py` を使う。

## 札から使う

`*.part.json` は場面一つに一枚。プログラムでは +Z が上、+X が右、+Y が奥、単位は m。中心から +X を向く角度を0度、+Y が90度。GLBへの変換は (x,z,−y)。札の `lens` は撮像面幅36 mmに対する焦点距離 mm。静的な広がり、点光源、視点は `make` 直後の時刻で測った。室内、座、六翼、四面は3秒、戸と海は5.482秒。昼夜は表示用の光の分類。時刻に連動する太陽は置いていない。床の高さ関数は立ち位置近くの支持面を返す。立ち位置以外に自由に歩くための地形データではない。

```python
import json, math
from pathlib import Path
from PIL import Image
import render

card = json.loads(Path("visit.part.json").read_text())
scene = render.make(card["name"])
v = card["views"][0]
angle = math.degrees(2 * math.atan(18 / v["lens"]))
rgb = scene.render(scene.time, v["eye"], v["look"], angle, 0.719, w=1152, aa=3)
Image.fromarray(rgb).save("work/example.png")
```

同一プロセスでの場面切替は直列で行う。内部の光線計算は OpenMP で並列化している。別のカメラから同時に描く場合はプロセスを分ける。

## 検査の読み方

- `samples.csv` はGLB内の全移動キーを元の曲線と比較。座標、四元数、倍率の各成分差が 0.000002 未満。転位の一次差分は0.35 m未満、二次差分は0.03 m未満、回転は0.03 rad未満、回転の二次差分は0.002 rad未満。
- `wings.csv` は30翼、芯のある羽根が計3,060枚。各翼の根元に重ねた45束の綿羽は別。骨の座標は `bones.json`、重なる羽根の根元と先端は `feathers.csv`。局所座標。初列は手根から指、次列は肘から手根、三列は肩から肘への線上で前後方向の層をずらす。検査は実測の鳥骨標本との照合を含まない。
- `placements.csv` は札で呼び出した実寸人物を再配置して、両足各9点と同梱時の高さを照合。1 cmを超える隙間で停止。各視点で中央に所定の部品が当たることと、周囲35本の光線が直近の面や部屋の壁で遮られないことを確認。座る位置の指定はない。
- `occlusion.csv` は室内の床と戸の前に置いた観測点から光源への経路。室内の1,517本は透明な代替形状も含めると1,461本、光を遮る実体だけでは401本が遮られる。門の前の1,551本では、戸が開くと光が通る本数が33本から1,551本になる。光源自体は0秒では消灯。
- `motion.csv` と `frames.csv` は圧縮後の全576コマを復号して測る。表示時刻のずれは1マイクロ秒未満。線形輝度の差0.10以上、または飽和した赤の変化0.0625超を記録。8コマ以内に逆方向に変化した画素が画面の0.5%以上なら点滅と判定する。隣接コマ間の平均絶対輝度差が0.06以上、または1コマで反転する画素が0.5%以上なら飛びと判定する。画面全体と8×8分割それぞれの平均輝度について、振幅0.10以上の往復を24コマの移動窓で数え、最大3回以上で停止。画面上を移動する明るい細線も測定に含む。医療上の安全保証はしない。
- `raw_motion.csv`、`raw_frames.csv` は同じ判定を符号化前の RGB に適用した値。時刻は両方とも MP4 のフレーム時刻を参照。
- `comparison.csv` は旧版の GLB を再生成し、六つすべて `baseline.sha256` と照合してから、新旧の部品名×材質ごとに頂点数・三角形数・初期姿勢の XYZ 幅を m 単位で出す。全190行のうち変更範囲外69行は面順・色・頂点属性・材質・変換もバイト比較。片側に無い部品は個数0、幅は空欄。照明・画角と描画結果の一致を測る表ではない。
- `elements.csv` は炎1,323本の端から端までの高さ（20.99〜79.7 cm、車輪を含む）、段の数、星の球、翼と顔・足中心を結ぶ光線の交差数、四面の開いた辺を集計。顔の向きは水平一周を0.1°間隔で調べ、手前を向く主軸は最大2本。横顔の端の見え方は絵で判断する。

## まだ弱い所

1. 熊の肩や豹の表情に硬さが残る。初見の二人による自由回答は未取得。`index.html` で一人ずつ試し、最初の言葉を記録する。入力は外部送信も永続保存もしない。
2. 獣・毛束・翼は体単位で動く。波で姿が隠れるが、体の体積に応じた押し波や毛束ごとの水切れは計算していない。
3. 火の透過、光の散乱、反射は付属の CPU 描画向け。汎用 GLB 表示では光の代替面の境が見えることがある。炎は手続き的な流れで、燃焼の物理計算は含まない。
