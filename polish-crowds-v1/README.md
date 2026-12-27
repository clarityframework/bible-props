# 丘、門前、灯

斜面で腰を下ろした100人と話す一人、門前で13人の輪から離れた一人、10個の陶灯を囲む30人。実寸の中景・遠景用。全員が合成人物。

## まず見る

[見本一式](preview/gathering.zip) を解凍し、index.html を開く。各組で時代・場所・行動を読み取り、自然に見える側または差なしを記録する。選んでから key.txt で照合できる。初見判定と投票は未実施。２本の MP4 は各５秒、24 fps、無音、連続再生用のループではない。各場面の比較用の視点は３回とも固定。

|場面|立体と配置|動き|
|---|---|---|
|丘|[hill.glb](models/hill.glb) ・ [配置](models/hill.json)|静止。手前から背中越しに見る|
|門前|[apart.glb](models/apart.glb) ・ [配置](models/apart.json)|14人の首の回転を GLB に収録。右の一人も輪を見ている|
|夜|[lamps.glb](models/lamps.glb) ・ [配置](models/lamps.json)|手と灯の形は固定。10灯の明るさの揺れは同梱描画器で再現|

立体には頂点色が入っている。汎用ビューアには照明・空・粒状の質感・灯火の時間変化は渡らない。見本に合わせるときは同梱の描画器を使う。形は組み立て済み。JSON の位置を上からもう一度足さない。

## ローカルで描く

Linux、C++17、OpenMP、GNU make、Embree 4 のヘッダと共有ライブラリ、Python 3、NumPy、SciPy、Pillow を用意した環境で本フォルダから実行する。画像の生成中は通信しない。動作例は Python 3.13、NumPy 2.5、SciPy 1.18、Pillow 13、GCC 14、CPU ４スレッド。別の設置先なら make に CPPFLAGS="-I/設置先/include" EMBREE="-L/設置先/lib -lembree4" を渡し、実行時の共有ライブラリの検索先も合わせる。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE
make -j2
python timing.py
python render.py work/check --width 1280 --aa 4
python render.py work/final --width 1280 --aa 25
python render.py work/close apart --frame 57 --width 1920 --aa 9
python cards.py
python measure.py
python poses.py work/poses
```

１場面だけなら出力先の後に hill、apart、lamps のいずれかを書く。横幅は16の倍数。画面比16対９。--aa は 1、4、9、16、25、36 のいずれか。各画素を何本の光線で調べるかを指定する。poses.py は動く２場面の調査用に各５時点の立体を出力する。

```python
from render import load, at, render
scene = load("apart")
meshes = at(scene, 57)  # 秒数は 57 / 24
image = next(render(scene, 1280, 9, 57, 1))
image.save("example.png")
```

## 動画を作る

FFmpeg、ffprobe、libx264 を使用。動画の追加検査は OpenCV、立体の形式検査は Node.js と gltf-validator が必要。すべてローカルから利用する。

```sh
python render.py work --clip --width 960 --aa 4
for name in apart lamps
do
  ffmpeg -v error -framerate 24 -i "work/$name/%03d.png" -an -c:v libx264 -threads 4 -pix_fmt yuv420p -preset medium -crf 12 -movflags +faststart "work/$name.mp4"
done
python motion.py work/apart.mp4 work/lamps.mp4
python frames.py work/apart.mp4 work/lamps.mp4
node validate.cjs models/*.glb
python compare.py work
```

出力先に既存の動画がある場合は別フォルダを指定。compare.py は枝の比較画像、書類、配置、指定先の MP4 を再梱包する。並び順を毎回抽選するため ZIP のハッシュは変わる。

## 作り直す

元の形から組み直す場合だけ、[部品表](使った部品.csv) の固定版のフォルダを同じ階層に置く。以下ではその親を INPUT とする。必要な入力は３つの GLB、stand200.npz、curves.npz、05-lean.npz。人物の組み立てコードと服の裁断は改修済みのものを同梱。入力元には書き込まない。

```sh
python prepare.py "$INPUT" --revision 3 --out work/new
for file in models/*; do cmp "$file" "work/new/${file##*/}"; done
```

第１・２回を再現するときは、作業枝で各 round の比較画像が初めて加わったコミットの本フォルダを別に展開して make、prepare.py、render.py の順で実行する。--revision と --aa は順に 1 と 9、2 と 16、3 と 25。後のコードの数字だけ戻しても初期の形には戻らない。

[直し方](直し方.md) ・ [検査と限界](検査.md) ・ [出典と条件](SOURCES.md) ・ [コードの許諾](LICENSE)
