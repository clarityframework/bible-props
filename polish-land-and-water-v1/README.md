# 湖岸、川と荒れ野

[試写用 ZIP](preview/banks.zip) を展開して index.html を開く。時代と場所の手掛かりを初見で試す場合は、まず左右から一方か「差を感じない」を選び、見えた場面とその理由を記入する。順番と左右は毎回変わる。3組が済むと版を表示する。回答はその画面内だけに残り、印刷可能。動画は比較後に下端から再生する。通信も鍵も不要。

|入口|配置|内容|
|---|---|---|
|[galilee.glb](scenes/galilee.glb)|[数表](scenes/galilee.json)|明け方のガリラヤ湖、岸の玄武岩と低いもや|
|[jordan.glb](scenes/jordan.glb)|[数表](scenes/jordan.json)|ヨルダン川、濁りと葦の穂|
|[desert.glb](scenes/desert.glb)|[数表](scenes/desert.json)|昼のユダの荒れ野、転石と乾いた谷|

GLB はそれぞれ単独で使える。単位は m、上は +Y。頂点色、画像、方向光 KHR_lights_punctual と透視カメラを読む。湖と川は5秒の緩い光の変化付き。水の反射と流れ、空、もや、地表の細粒は付属描画器で合成するので、汎用ビューアでは見え方が違う。人物は静止。谷では強い天頂光と照り返しで熱を表現した。

数表、札、banks.py は X 東、Y 北、Z 上。GLB へは (x,z,−y)。各場面の origin_in_source は元の地形上の基準点。parts の原点、+X から +Y へ正の角度、ローカル倍率の順で読み、頂点を拡縮・回転してから移動する。地表や石は位置を頂点に保持。light は太陽へ向かう単位ベクトル、直達RGB、全天の間接RGB、地方平均太陽時、sources にある空のファイル名。view の lens は横36 mm換算。stand は既存人物と入れ替える位置。

## 再現

Linux、Python 3.12、[依存パッケージ](requirements.txt)、C++17、OpenMP、Embree 4 ヘッダーと libembree4.so.4、動画には FFmpeg と ffprobe（libx264 対応）を使う。入力は展開済み。作業用にフォルダを複製して、ここで実行する。既存の出力を同名で更新する。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
sh compile.sh
python build.py 3
python banks.py
python test_parts.py
python draw.py 1
python draw.py 2
python draw.py 3
python movie.py
python check_movie.py
python pack.py
```

一枚だけならコンパイル後に `python draw.py 3 galilee`。Python からは `from banks import jordan`、`s = jordan()` で配置を取得し `s.world(0)` で各部品の頂点・面を列挙できる。GLB の照明時刻を固定して検査する場合は `python build.py 3 work/poses` で各7点を追加出力。形式の再検査は Node.js と gltf-validator がある環境で `node validate.cjs`。

[部品と版](使った部品.csv) ・ [出典と条件](SOURCES.md) ・ [測定と限界](一覧.md) ・ [直し方](直し方.md) ・ [初回](round1/ちがう所.md) ・ [2回目](round2/ちがう所.md) ・ [3回目](round3/ちがう所.md)
