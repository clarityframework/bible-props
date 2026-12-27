# 夜明けの川と木立

[比較セット](preview/garden.zip) を展開して index.html を開くと、3組を順不同で比べられる。A と B を選んでから key.txt を開く。素材、時間帯、視線の行き先がどこまで絵だけで伝わったかも記録できる。結果に制作者の票は入れない。

|呼び名|見えるもの|配置と光|動画|
|---|---|---|---|
|fork|四筋の川と細い岸を上から|[川](models/fork.json)|5秒、空の反射と日なたの移動|
|twins|両岸の木を通して実と奥の谷へ|[木](models/twins.json)|静止画|
|path|オリーブの根元と無人の道|[道](models/path.json)|5秒、葉を抜ける光|

同じ水辺を高所と水際の2方向から見た。道だけ別の林。いずれも人物を出さない風景。葉や幹、地表の形は固定。光量と色、木陰の明暗、細波のきらめきが変わる。動画は頭から末尾まで見る一方向の変化で、ループ用ではない。

## ここで描く

Linux、Python 3.13、NumPy 2.5、SciPy 1.18、Pillow 13、GCC 14、OpenMP、Embree 4 のヘッダーと共有ライブラリ、Make を使用。動画化に FFmpeg と libx264、検査に ffprobe、OpenCV、Node.js と gltf-validator を使用。各ツールは事前に用意する。以下はこのフォルダでオフラインで実行する。

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
make
python render.py work
python render.py work twins --aa 25
python render.py work path --width 960 --aa 9 --frame 57
python cards.py
node validate.cjs models/*.glb
```

3枚を納品画質で出すには `python render.py work --aa 25`。標準は横1280、4標本。カメラを固定し、枝を遮る光線と水面からの反射、空気中の散乱を先に計算する。GLB を単独で開くと形と頂点色が見える。空、水、光の再現には同梱の描画コードを使う。

```sh
python render.py work --clip --width 960 --aa 16
for k in fork path
do
  ffmpeg -loglevel error -framerate 24 -i "work/$k/%03d.png" -an -c:v libx264 -threads 4 -pix_fmt yuv420p -preset medium -crf 15 -movflags +faststart "work/$k.mp4"
done
python motion.py work/fork.mp4 work/path.mp4
python frames.py work/fork.mp4 work/path.mp4
python compare.py work
```

## 別の場面から使う

各 *.part.json に呼び出し、時刻区分、立ち位置、視点、使用範囲を記録。Python の `render.load("path")` は配置表と、名前・頂点・三角形の組を返す。座標は m、上は +Z。標準 GLB の +Y を geometry.py の BASIS で変換済み。各ファイルは原点と軸を共有し、移動ゼロ、回転ゼロ、倍率1で読む。川の4区画、林の3区画をそれぞれ組にする。両方の組を同じ場所に重ねない。

3段階の絵は round1、round2、round3。各 compare.jpg は左が直す前、右が後。カメラの数値は cameras.json。元の絵との違いは [第1段階](round1/比較.md)、続きは [第2段階](round2/比較.md) と [第3段階](round3/比較.md)。上流のファイルを改めて用意する必要があるのは形から作り直す場合だけ。

[作り直し](直し方.md) ・ [検査と残る点](検査.md) ・ [由来と条件](SOURCES.md) ・ [使用ファイル](使った部品.csv) ・ [MIT](LICENSE)
