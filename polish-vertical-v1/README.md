# 縦の三景

[見本 ZIP](preview/polish-vertical-v1.zip) を展開し、最初に index.html を開くと、左右を入れ替えた3対を比べられる。時代・場所・何をしているかを記入してから選ぶ。3対を見終えるまで名前と順番は表示されない。記入はこのページ内だけに残り、再読み込みで消える。全9枚と無音の動画2本を見る場合は stills.html を使う。

|キー|構図|内容|
|---|---|---|
|tomb|敷居から22.2 cmの高さで見上げる|1世紀のエルサレム近郊を想定した岩窟墓。丸石が開くにつれ、外の人と道、室内の布に当たる光が見える。5秒|
|storm|石の岸から高波を挟んで商船を見る|古代東地中海を想定。上半分は空。船は荒天の動きの2秒目を静止させた|
|candle|机の火を中心に本と人物を左右に分ける|16世紀の西欧を想定。火の上に余白。5秒。文字は[配置例](checks/letter.jpg)だけにある|

## 一場面を描く

Linux x86-64、Python 3.12、[必要なパッケージ](requirements.txt)、GNU make、C++17、OpenMP、Embree 4 のヘッダとライブラリを用意する。映像は FFmpeg の libx264 対応版を使用。このフォルダ内で実行する。動作中に通信や鍵は必要ない。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
make
mkdir -p work
python3 - <<'PY'
from PIL import Image
from stage import make
s = make('tomb')
Image.fromarray(s.frame(60)).save('work/half.png')
PY
python3 still.py 3 1080 9 work
```

- RGB、幅1080、高さ1920。幅を引数で変えた場合は縦横比16対9で高さを丸める。横1280の検討用は `python3 still.py 3 1280 6 work`。末尾にキーを列挙すると場面を絞れる。
- Python の `make` は同じプロセスで一度に1場面。次の場面を開くと前のものは無効になる。`s.frame(i, w=1080, samples=4, rev=3)` は0〜119。storm は静止。静止画本番は119、各画素9本、動画は4本。1・2回目の再現には下表の各版にあるコードと模型を組にして、当時の版番号と7本を使う。
- `placements/` はメートル、Z上、水平の基準は+X、Z周り反時計回りが正。items は名前、出典、移動量、角度、倍率、中心、寸法、三角形数。camera の lens は横36mm換算。light の sun は光源へ向かう単位ベクトル、lamps は点光源の基準位置。人物の手足の計測点は landmarks。
- `models/` はY上の単体GLB。表の (x,y,z) から (x,z,−y) に対応する。静止部は配置済み。動く部品だけ中心と寸法は局所座標。表の animation.node が対象で、motion の各コマで拡縮・回転（四元数 xyzw）・移動の順に配置。ビューアでは GLB 内蔵アニメーションを1回再生すればよい。空、反射、陰影、炎による照明は専用描画で加える。立つ人を含む完成構図を act として呼び出す。空の足場は提供しない。

## 映像と再検査

```sh
python3 films.py
bash encode.sh
python3 video_check.py
python3 replay.py
python3 verify.py
python3 inventory.py
python3 motion_check.py
node validate.cjs
python3 pack.py
node gallery_test.cjs
```

各動画は24 fpsで120コマ。キーの最後は119/24秒、表示時間は5秒。`python3 films.py candle` のように一方だけ作り直せる。エンコードと検査には両方の画像列が必要。検査には Node.js 22、gltf-validator 2.0.0-dev.3.10、unzip を使用。生成時は work、checks、preview の同名ファイルが更新される。[検査記録](検査.md)・[弱い所](弱い所.md)・[直し方](直し方.md)・[利用条件](資料.md)・[部品と版](使った部品.csv)。

|比較|修正記録|版|
|---|---|---|
|[元画像と初回](round1/pairs.html)|[光と縮尺](round1/ちがう所.md)|e2b03dc|
|[初回と2回目](round2/pairs.html)|[光の通り道と波の距離](round2/ちがう所.md)|b4036ee|
|[2回目と3回目](round3/pairs.html)|[継ぎ目と反射](round3/ちがう所.md)|bc038f4|
