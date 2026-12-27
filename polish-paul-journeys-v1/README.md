# 石道から窓辺まで

1世紀頃の地中海を題材にした六つの組み立て例。人物、衣服、道具、足元はモデル内にある。使うだけなら元の部品集は不要。まず preview/six-scenes.zip を展開し、index.html を開く。A/B の照合には key.txt、各修正の見比べには progress/ を使う。左上から右下へ、初回、修正1、修正2、修正3の順。

|ID|人数|撮影内容|光|
|---|---:|---|---|
|road|2|里程標に沿って進む二人の背中|石を斜めに照らす昼|
|quay|2|岸で吊り荷を導く人と船上で合図する人|海の側から夕日|
|storm|3|うねりに船腹が隠れる遠景|嵐の拡散光|
|shore|4|岸で火に手を寄せる人々|雨空と二つの火光|
|forum|9|話し手と足を止めた八人|低い斜光|
|room|2|窓際での口述と筆記|格子越しの光|

## 再生と描画

models/ の GLB は標準 glTF 2.0、単位 m、Y 上。隣の同名 JSON と Python 内は Z 上、右手系。GLB の (x,y,z) は表の (x,−z,y)。parts の at、yaw_deg、scale は配置時の変換、bounds は変換後の両端。人の基準位置と体格は people、左右の接地は feet。変換はモデルに反映済み。重ねて掛けない。camera は eye から look への視線と 36 mm 幅換算の lens、light は太陽方向と点光源位置。GLB 単体で動くのは岸の頭と火、広場の頭と腕。空、雨、波の白い反射、火の照り返しには付属描画器を使う。

動作確認は Linux x86-64、Python 3.13.5、NumPy 2.5.5、SciPy 1.18.1、Pillow 13、G++ 14、GNU Make、OpenMP と Embree 4 の開発用ヘッダー・共有ライブラリ。照合用だけに OpenCV 5.1、Node と gltf-validator、動画化に FFmpeg と libx264 を用意。ビルドから書き出しまでローカルで完結する。ここを作業ディレクトリにする。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
make light.so contact.so
mkdir -p work
python play.py room work/room.jpg
python play.py forum work/mid.jpg --frame 57
python cards.py
python interlock.py
node validate.cjs models/*.glb
for scene in shore forum
do
  python play.py "$scene" "work/$scene" --clip --width 832 --aa 2 --ao 4
  ffmpeg -loglevel error -framerate 24 -i "work/$scene/%03d.png" -an -c:v libx264 -threads 4 -pix_fmt yuv420p -preset medium -crf 17 -movflags +faststart "work/$scene.mp4"
done
python frames.py work/*.mp4
```

ヘッダーの位置が異なる場合は make に CPPFLAGS=-I/任意の場所/include を渡す。開発用リンクだけが見える場合は EMBREE=-lembree4 を使う。モデルの動きは毎秒24コマで終端を含め121点。動画は終端を重ねず 000〜119 の5秒。無音。再生成の入力は SOURCES.md、編集手順は 直し方.md、比較と試験の範囲は 比較.md と 検査.md にある。
