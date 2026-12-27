# 4世紀の広間・書記室・湖岸

初見で比べる場合は [council.zip](preview/council.zip) を展開し、最初に index.html を開く。絵を押し、見えた場所・時代・動作と理由を記入する。3組が済むまで左右の版を示さない。差がなければ「差を感じない」を選べる。記録はブラウザ内の一時表示で、印刷できる。通信・送信・ログインなし。下の動画は比較を済ませてから見る。

|場面|部品|配置|動くもの|
|---|---|---|---|
|長椅子で聴く16人|[aula.glb](scenes/aula.glb)|[数表](scenes/aula.json)|窓影の移動、時間圧縮|
|夜、紙を読む二人|[scribe.glb](scenes/scribe.glb)|[数表](scenes/scribe.json)|顔の向きと小さなうなずき|
|荷と小舟|[shore.glb](scenes/shore.glb)|[数表](scenes/shore.json)|静止|

GLB は独立した完成場面。標準の上 +Y、前方カメラ軸 −Z、単位 m。埋め込み画像、頂点色、カメラ、KHR_lights_punctual を有効にする。最初の二点には5秒の動きあり。試写の空・水鏡・反射光・布表面の細部は専用描画なので、他のビューアの陰影とは異なる。

配置 JSON と札は上 +Z。GLB へは (x,y,z) を (x,z,−y) に写す。部品原点はメッシュの原点で、変形を面に焼いたものは場面の原点と共通。回転は +X から +Y へ正の度、倍率はローカルの各軸。view.lens は横36 mm換算。light は光源方向、光色、間接光、天頂、地平、露出、霧係数の順。夜は月方向と灯芯位置。札の stand、seat は既存人物を置換するための点で、同じ位置に二重に置かない。

## ローカル再生

Linux で Python 3.12、[3パッケージ](requirements.txt)、C++17・OpenMP、Embree 4 のヘッダーと libembree4.so.4、動画用に FFmpeg・ffprobe（libx264 対応）を用意。4 CPU スレッドで検査した。このフォルダを作業ディレクトリにする。既存のファイルを残す場合はフォルダを複製してから実行する。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
sh compile.sh
python build.py 3
python lake.py
python test_parts.py
python draw.py 1
python draw.py 2
python draw.py 3
python movie.py
python check_movie.py
python pack.py
```

1枚だけならコンパイル後に `python draw.py 3 scribe`。動きの検査用には `python build.py 3 work/samples` で開始・終了を含む20コマ刻みの静止GLBを追加で作れる。任意で Node.js と gltf-validator を用意し `node validate.cjs` で形式を検証。比較用の左右並びは [直し方](直し方.md) を参照。

[使用記録](使った部品.csv) ・ [許諾と出典](SOURCES.md) ・ [測定値と弱い所](一覧.md) ・ [初回](round1/ちがう所.md) ・ [2回目](round2/ちがう所.md) ・ [3回目](round3/ちがう所.md)
