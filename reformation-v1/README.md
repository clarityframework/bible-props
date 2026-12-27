# 木製活版印刷機と近世の室内

preview/print.zip を展開して index.html を開くと、最初は説明なしの作業場だけが表示されます。答えを開くと動きと比較用の41枚（1280×720）が続きます。画像を選ぶと原寸で読めます。通信は不要です。pull.mp4 は音声なし、864×486、24コマ毎秒、8秒です。

## 置き方

scenes/ 内の GLB は m 単位で上が +Y、カメラ側が +Z、右が +X。作図と grips.csv は右手系の Z 上向きで、glTF への変換は (x,z,−y) です。床と机に置く小道具の基準高さは0です。

|ファイルの幹|内容と使い方|
|---|---|
|shop と press|両方を同じ原点・拡大率1で重ねます。前者に作業場、乾燥中の紙、活字箱、後者に機械と版、インク玉があります。後者だけでも動きます|
|cell、lecture、tower、supper、gaol|小部屋、講義室、城の書斎、商家の食卓、牢。手前は撮影用に開けてあります|
|steps、market、wharf|掲示した木戸と石段、広場、布の荷に本を入れた川港。近景用の街路です|
|spectacles、glass、quill、candle、seal、letter|めがね、砂時計、羽根ペン、ろうそく、封の印、手紙。desk に1つずつ重ねられます|
|pocket、chain|小型の聖書と鎖付き大判聖書。机に置くとき鎖は +X に約0.85 m 空けます|
|desk、pages|単体用の机と英独2枚の校正紙。後者は机一体です。en.txt と de.txt に読みに対応する本文があります|

## 一度刷る

Impression を時刻0から再生し、回転と移動、紙のモーフを有効にします。終点を含む193キーです。単発用なので自動反復は切ります。grips.csv の frame は0始まり、座標は握り中央、またはつまむ位置の目安です。各行の target を選んで手の位置を拘束します。

|秒|操作|target|
|---|---|---|
|0〜1.30|インク玉で版にインクを付け、玉を台に戻す。紙押さえを閉じる|dauber-1、dauber1、frisket|
|1.03〜1.96|紙を張った枠を伏せる|tympan|
|2〜2.93|巻き胴を回し版台を0.96 m送る|rounce、bed|
|3〜3.91、4.11〜4.95|棒を引き、木ねじを回して圧板を約41 mm下げ、圧を抜く|bar|
|5〜5.94|版台を戻す|rounce、bed|
|6〜7.54|紙枠と紙押さえを順に開く|tympan、frisket|
|7.54〜8|刷った紙を端から持ち上げる|leaf|

## 再生成

Debian 13、Python 3.12、C++17、OpenMP、Embree 4（開発用ヘッダと libembree4.so.4）、Node.js と npm、ffmpeg・ffprobe（libx264対応）を用意します。既存の GLB・ZIP を見るだけならインストール不要です。この README の場所から実行します。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
npm install --no-save --no-package-lock gltf-validator@2.0.0-dev.3.10
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
mkdir -p textures
sh compile.sh
python src/surface.py
python src/typecase.py
python build.py
python check.py
node validate.cjs
python build.py work/album
python pack.py work/album
```

再描画には新しいフォルダ名を使います。動画は上書きしません。単独の試し描きには python src/show.py shop-0 tower-1 を使います。出力は work/first/ です。

## 検査

- GLB 20点の形式検査はエラー・警告0、最大10,403,548バイト。出力したモデルから再生・撮影しています。
- 23個の動くノードの全頂点について、連続3時点の中央と前後の中点との差、およびその2区間の道のりと直線距離の差の半分を測定。最大13.46 mmと1.37 mmで、18 mmまたは6 mmを超える1コマの飛びは0件。motion.csv が全結果です。版台の往復、紙枠、圧板の接触、紙の持ち上げを別に検査します。
- 手の表は8点 × 193時点。動画192コマの復号後、隣接コマの平均輝度差は最大0.81%、前後が暗い単発の白画素は最大0.102%です。両紙面の近景で字の重なりを確認しました。

## 残る課題（影響の大きい順）

1. 初見の第三者による年代の判定は未測定です。見た目は中央・西ヨーロッパの複数の例から組んだ一案です。
2. 一度で小さな一面を刷る例です。作業時間は短縮しています。紙とインクの転写は、加圧中に印刷面と無地面の前後を入れ替えて表します。紙押さえとインク玉の操作は一部が並行し、作業者は含みません。
3. 屋外は正面からの撮影向けで、建物の裏や水面の遠方に限りがあります。ガラスの透け方や光沢は再生環境で変わり、細かい陰影に粒が残ります。

[資料と条件](資料.md) ・ [調整と追加](直し方.md)
