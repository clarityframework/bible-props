# 金地と群青の六景

座と光、六翼、四面、海から立つ四獣、開く戸、室内の使いを組み替えるための立体部品。絵の下絵や外部テクスチャは使っていない。英語の抜粋と造形上の解釈は「文と形.md」に収めた。

## 最初に見る

`preview/visions.zip` を展開し、題を伏せて見る場合は先に `index.html` を開く。ネット接続は不要。六枚の表示順を毎回変え、入力を終えるまで題を出さない。評点と回答が残るのはその画面だけ。ローカルファイルを開けない場合は展開先で `python -m http.server 8024 --bind 127.0.0.1` を起動し、同じ端末の [ローカル画面](http://127.0.0.1:8024/) で開く。終了は Ctrl+C。通常の鑑賞では以下の動画と静止画を直接開ける。静止画の末尾 1 と 2 が一組。全24組の視点と時刻は `views.csv` に記録した。

| 部品 | GLB | 動画 | 静止画の組 |
|---|---|---|---|
| 白衣の使い・入退場 | visit | visit.mp4 | room, appear, depart, messenger, backlit, feather |
| 座・七つの灯・火と水 | court | court.mp4 | throne, gold, lamps, glass, river |
| 海から現れる四体 | deep | deep.mp4 | sea, emerge, lion, bear, leopard, iron |
| 戸・雲・落ちる星 | doors | doors.mp4 | gate, cloud, stars |
| 六翼 | six | 静止モデル | seraph, veil |
| 四面 | four | 静止モデル | creature, faces |

各動画は無音、896×504、24コマ毎秒、各6秒。JPEG は1152×648。背中を向けた人物の足裏から頭頂は1.700 m。上部の光、白い頭巾には人の目鼻を造形していない。人の比較対象を消すにはレンダー時に `World("court", omit_witness=True)` を使う。

## 再現する

GLBだけを見る場合は `models/` から開く。Yが上、長さはメートル。動く四場面には標準の `Passage` を収録。0〜6秒の145個の時刻を線形補間する。最初にアニメーションを再生しないビューアでも構成を見られるよう、動くノードの初期姿勢には3秒の値を置いた。背景の空、海の時間変形、反射、火の流れ、室内での透明度、光源と影の計算は専用描画で再現する。汎用ビューアではこれらに差が出る。

再生成はこのディレクトリで行う。動作確認は Debian 系 Linux x86-64、Python 3.12、GCC 14、Embree 4 のヘッダと共有ライブラリ、FFmpeg 7.1（libx264 と ffprobe）、Node 24。別途必要なら OS のパッケージ管理で g++、libembree-dev（4系）、ffmpeg、python3-venv、nodejs、npm を用意する。作業用に約1.5 GBの空きを確保する。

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
python render.py
python shoot.py
python movie.py
python check_movie.py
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
- `wings.csv` は30翼、計3,060枚。骨の座標は `bones.json`、重なる羽根の根元と先端は `feathers.csv`。局所座標。初列は手根から指、次列は肘から手根、三列は肩から肘への線上で前後方向の層をずらす。検査は実測の鳥骨標本との照合を含まない。
- `placements.csv` は札で呼び出した実寸人物を再配置して、両足各9点と同梱時の高さを照合。1 cmを超える隙間で停止。各視点で中央に所定の部品が当たることと、周囲35本の光線が直近の面や部屋の壁で遮られないことを確認。座る位置の指定はない。
- `occlusion.csv` は室内の床と戸の前に置いた観測点から光源への経路。室内では1,517本のうち433本が遮られ、1,084本が通る。門の前の1,551本では、戸が開くと光が通る本数が33本から1,551本になる。光源自体は0秒では消灯。
- `motion.csv` と `frames.csv` は圧縮後の全576コマを復号して測る。表示時刻のずれは1マイクロ秒未満。線形輝度の差0.10以上、または飽和した赤の変化0.0625超を記録。8コマ以内に逆方向に変化した画素が画面の0.5%以上なら点滅と判定する。隣接コマ間の平均絶対輝度差が0.06以上、または1コマで反転する画素が0.5%以上なら飛びと判定する。画面全体と8×8分割それぞれの平均輝度について、振幅0.10以上の往復を24コマの移動窓で数え、最大3回以上で停止。画面上を移動する明るい細線も測定に含む。医療上の安全保証はしない。

## 出力での実測

光路と動画の値はモデルと視点を固定した場合の値。六つのGLBは再生成でバイト単位の一致を確認し、形式検証ではエラーと警告がいずれも0件だった。動画の最終結果は motion.csv に一行ずつ載せた。画面が切り替わる演出を加えたり、符号化条件を変えたりした場合は再測定する。

## まだ弱い所

1. 初めて見る人の宗教画らしさの評点は未取得。特に獣の肩の輪郭、金の台の反復、左右対称の翼には造形の硬さが残る。
2. 波と獣の動きは別々に計算している。水線は実際の面で隠れるが、獣の体積に応じて海を押しのける計算はない。獣の下半身は水面下に置く想定。
3. 金地と雲の散乱、炎の明るさ、翼の骨の比率は絵画的な近似。翼の個々の羽ばたきや落下する星の地表への衝突は含まない。
4. 透過や反射は付属レンダー向け。金地と白い面は汎用ビューアの露出で色が変わる。
