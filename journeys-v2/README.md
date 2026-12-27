# 旅の道と野営地　第2版

[見本 ZIP](preview/journeys-v2.zip) を展開し、index.html を開く。境界を左右に動かすか「横に並べる」で、同じ視点と照明の前後を比べられる。32視点、40組。地名を伏せて見るときは一覧より先に test.html を開く。9枚の記入欄と照合表があり、入力は送信しない。

各行の GLB はそのまま読み込める。Python や撮影用ライブラリはモデルを開くだけなら不要。モデルの原点付近に寄り、遠景を含めるときはクリップ終端を6000 m程度にする。カメラ位置は [views.csv](views.csv) と各札に記録した。

|場所|内容|札|
|---|---|---|
|[wild](assets/wild.glb)|荒れ野、アカシア、谷に続く道。手前は細かい靴底の跡|[荒れ野](wild.part.json)|
|[passage](assets/passage.glb)|岩壁、横に傾いた地層と縦の割れ目、崖下の道|[峠](passage.part.json)|
|[assembly](assets/assembly.glb)|50張りの天幕、繕い、火と消え跡、水がめ、荷、つなぎ場|[大規模野営](assembly.part.json)|
|[snow](assets/snow.glb)|落葉樹と雪の載るもみの木、積雪面に残った足跡|[雪道](snow.part.json)|
|[spring](assets/spring.glb)|泉、湿った岸、ヤシ、枯れ井戸、祭壇、墓|[水場](spring.part.json)|
|[ferry](assets/ferry.glb)|川、浅瀬と葦、木道、渡し舟、引き綱|[渡し場](ferry.part.json)|
|[via](assets/via.glb)|多角形の敷石、里程標、街道沿いの墓、松と低木|[石の道](via.part.json)|
|[camp](assets/camp.glb)|家族の天幕、炉、寝具、鞍、荷車、杖、革袋|[野宿](camp.part.json)|
|[post](assets/post.glb)|門、宿屋、検査台、待っている人の列|[宿場](post.part.json)|

[資料と条件](SOURCES.md) ・ [直し方](直し方.md) ・ [弱い所](弱い所.md)

## 使い方

1 m が1単位。Python、札と CSV の座標は X が東、Y が北、Z が上。GLB 内は (X, Z, −Y) で Y が上。stand は X、Y と、+Y から反時計回りの角度。床は呼び出した場所の ground(x,y) で得る。札の lens は撮像面幅36 mm 相当の焦点距離。札の sun は朝の方向。空、砂塵、屈折、反射は付属描画器の効果。火は wick-N が光源、flame-N が形。指定した座り位置はない。

Linux x86-64、Python 3.12、g++、make、OpenMP、Embree 4 のヘッダーと libembree4.so.4 を使用。このディレクトリで実行する。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
make
python3 verify.py
python3 parity.py
```

```python
from places import build
from angles import camera
from view import pack, draw

s = build("passage", seed=19, red=0.0)
x, y, yaw = s.stand[0]
print(x, y, s.ground(x, y), yaw)
im, elapsed = draw(pack(s), camera("passage"), "morning", 960, 2, 3, s.lights)
im.save("pass.jpg", quality=94)
```

照明は morning、noon、evening、moon、dust。峠の赤み red は0から1。既定は0。赤みは岩と地面の色だけに作用する。

## 岸と水面を交換する

[水位一覧](banks.csv) の removable_node で水面を外す。川は river で基準水位 −0.309 m、泉は spring-fed で −0.319 m。地面、岸の石、渡し、岸草を残す。水面だけを置き換え、同じ水位に合わせる。

- 川の[岸線](ferry-bank.csv)と[水深](ferry-depth.csv)、泉の[岸線](spring-bank.csv)と[水深](spring-depth.csv)。岸線の各行は地形の三角形と基準水面との交線。両端を XY で記載し、water_z_m を共通の高さとする。線の順は地形の面の順。
- 水深表は出力前の水面格子の各頂点で地形を補間した。bed_z_m が地面、水深は max(水位 − 地面, 0)。浅瀬で付属の水を再現するときだけ alpha を使う。岸の外まで格子を延ばし、地面の裏で終わらせている。水位を動かす場合は [直し方](直し方.md) を参照。

## 検査

|検査内容|結果と記録|
|---|---|
|地面|[断面の設計値](profiles.csv) 5,079行。道幅0.60〜2.50 m、縁の移行0.30〜0.779 m、中央と路肩の高低差1.40〜4.40 cm。元の起伏、表面粒、圧痕を加える前の値。石道は前版の幅4.2 m。|
|峠|[落石1,066個](burial.csv) の中心で地面から下の割合を測定。高さの22.95〜47.30%。|
|野営|[配置表](tents.csv) の50張り、倍率3種、向きは−18.78〜18.72度。布と継ぎは12通り。入口・綱を含む長方形同士の重なり0組。|
|雪と街道|雪道は葉のない木6本、もみ9本。石道はイトスギ4本、松3本、低木、石の墓3基。|
|水辺|岸の湿りは川0.88〜1.90 m、泉0.74〜1.63 m。水深は川18,615点、泉7,161点。|
|立ち位置|各札から呼び出して1.70 mの人形を各10地点に配置。[かかと](feet.csv) のずれ最大約8.55 mm、左右各9点の[靴底](soles.csv)で最大9.14 mm。|
|道と視点|[各19,231本の通路検査](lanes.csv) と[札の36画角](sights.csv)を通過。中央通路の0.90 m幅で201列×13点の高さ、頭の上と水平5段の障害を調べた。terrain_corridor_m は周囲の地形に使う元の幅。|
|保持部分|[全127組](compare.csv)についてノード数、展開後の三角形数と XYZ の広がりを両版から集計。固定した40組すべてで頂点、面、配置まで一致。草の根の高さや移設した荷は変化を別記。|
|GLB|[形式検証](validation.csv) で9個のエラー・警告はいずれも0。最大25,196,792 B。再計算した形と納品ファイルのデータを照合。|
|識別|初見の2人による判定は未実施。test.html の全9回答と表示を自動検査し、人による判定とは分けた。|

## 生成し直す

既存の assets と stills がある場合は先に退避する。出力先の新規作成を前提とする。Python の検査には最適化オプションを付けない。

```sh
python3 render.py assets
python3 verify.py --write
python3 verify.py
python3 parity.py
npm install --no-save --no-package-lock gltf-validator@2.0.0-dev.3.10
node validate.cjs
python3 render.py stills
```

見本を再作成する場合は、同じリポジトリにある前版を prior に展開して描画する。Node.js 24 と unzip を使って比較画面も検査できる。

```sh
a=629783cd26d62947c6223e71b58172af1ffe20d1
git fetch --depth 1 origin "$a"
mkdir prior
git -C .. archive "$a" journeys-v1 | tar -x -C prior --strip-components=1
(cd prior && make EMBREE=-l:libembree4.so.4 && python3 verify.py && python3 render.py stills)
python3 parity.py prior
python3 details.py prior work/before
python3 details.py . work/after
python3 pack.py prior
node check_gallery.cjs
```

撮影位置の一致は、基本36組について同一の angles.py と各版の撮影記録で確認する。接写4組は共通の details.py から両版の地形と描画器を呼ぶ。ZIP 内には前後各40枚、検査表、資料、弱点を収録。水面交換用の個別の座標表は GLB と同じフォルダ階層にある。
