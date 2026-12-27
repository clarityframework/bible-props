# 野営地から川沿いの穀倉まで

[見本のZIP](preview/joseph-story-v1.zip) を展開し、index.html を開く。最初は絵を1枚ずつ見て、6つの場所から選ぶ。結果は6問を終えるまで表示しない。「全景と細部」で全33枚を順に閲覧できる。絵を押すと2倍表示。採点は端末内だけで行い、名前の入力も記録の送信もない。

|場所|モデルと札|ZIP内の番号と見る所|
|---|---|---|
|カナンの野営地|[camp](models/camp.glb)・[札](camp.part.json)|01～04。天幕、石縁、**03は底から空**、上着|
|隊商の道|[road](models/road.glb)・[札](road.part.json)|05～07。谷道、香料・乳香・没薬と荷鞍、地面に刻んだ66個のひづめの跡|
|エジプトの役人の家|[house](models/house.glb)・[札](house.part.json)|08～11。柱の部屋、中庭、戸と「家」、地機の作業室|
|牢|[cell](models/cell.glb)・[札](cell.part.json)|12～14。採光口、のぞき窓のある戸、足かせ|
|宮殿の広間|[hall](models/hall.glb)・[札](hall.part.json)|15～19。列柱と座、奥の壁の2語、銀の杯、指輪|
|穀倉|[plenty](models/plenty.glb)・[札](plenty.part.json)、[famine](models/famine.glb)・[札](famine.part.json)|20～29。7年の蓄えと7年の不足。庭、上口、下口、升を同じ角度で対にした。書記机と銀の包み|
|寸法確認|[gauge](models/gauge.glb)・[札](gauge.part.json)、[fittings](models/fittings.glb)・[札](fittings.part.json)|30～33。木型の全身と手元3点|

[資料の表と年代](資料.md)・[壁の字の一覧](inscriptions.csv)・[数値の変更と追加方法](直し方.md)・[測定結果](checks.json)・[利用条件](LICENSE)

## 部品を使う

GLB は glTF 2.0 対応のソフトでそのまま開ける。表面画像は内蔵。光とカメラは別に設定する。すべてのモデルと同名の `*.part.json` がこのフォルダにある。下記の単体部品12点は models 内で各1ファイル。設置済みの物も独立したノードを選べる。

|用途|ファイル名（拡張子 .glb）|配置の目安|
|---|---|---|
|家・牢の戸|wood_door、prison_door|左の軸。設置済みは HouseLeaf、CellLeaf。回転角を0～110°にして extras.hand を掛ける。牢を開ける前に LockBar と Knot を外す|
|ふた・麦袋|grain_lid、grain_sack、travel_sack|底面中心。ふた半径0.426m、口の内半径約0.34m。設置済みは Lid0～4、Stock 番号または Left 番号|
|宝飾・器|silver_cup、seal_ring、weighed_silver|卓上。広間では SilverCup、Signet、穀倉の机では Purse|
|上着・香料|sleeved_coat、spice、incense、myrrh|上着は木型の足元から4.1cm上げる。袖に合わせて腕を広げる。袋は底を接地|

1単位は1m。札と Python は +Z が上、+Y が奥、+X が右。glTF は (x,z,−y) で上が +Y。戸の回転軸もこの変換に従う。stand は [x,y,向き°]。向き0は −Y、上から見て反時計回りが正。size_m は遠景込みの幅、奥行、高さ。札の太陽は最初の視点の光源方向。各視点の昼光は src/views.py の HOURS を使う。レンズは画面幅36mmに対する焦点距離。

## オフラインで再現する

この README があるフォルダで実行する。見本と GLB の閲覧にビルド環境は不要。生成と検査は Linux、Python 3.12、requirements.txt 記載の3パッケージ、Make、g++、OpenMP、Embree 4 のヘッダーと共有ライブラリ、Node.js 24、gltf-validator 2.0.0-dev.3.10 を用意した。手元に依存物がある場合の例を示す。工具の保管場所は環境に合わせる。

```sh
python -m pip install --no-index --find-links /opt/wheels -r requirements.txt
make
python -c "import parts; s=parts.load('camp'); print(parts.ground(-.32,0),s.size())"
python test_parts.py
NODE_PATH=/opt/tools/node_modules node validate.cjs
python src/render.py --width 1600 --samples 4 --ao 7 bottom shaft
```

- ヘッダーの位置を指定する場合は `make CPPFLAGS=-I/opt/embree/include EMBREE="-L/opt/embree/lib -lembree4"` とし、実行時にもその共有ライブラリを見えるようにする。
- `parts.load('house', angle=81)` で読み込んだとき、`s.nodes` は部品ごとの頂点と三角形。先頭3列が xyz。照明計算と地面検査はプロセスごとに最後に読んだ1場面が有効。ground は立ち位置付近の床用で、上層や家具上の高さには使わない。水ためでは中心から半径0.533m以内を底の探索域にしている。
- 全体を作り直す場合は次を順に実行する。既存の出力を更新する。

```sh
python src/materials.py
python src/build.py
python cards.py
python test_parts.py
NODE_PATH=/opt/tools/node_modules node validate.cjs
python src/render.py --width 1600 --samples 4 --ao 7
python pack.py
```

## 測定と限界

- GLB 21点で形式エラーと警告は0件。最大20,531,720バイト。直径の狭い首と広い下部を同じ岩壁でつなぎ、深さ4.526m。穀倉は建物・机など43ノードの頂点位置が両版で一致した。
- 札を読み、1.700mの木型を16か所に置いた。足裏の頂点と追加の格子点で地面との差は最大6.955mm。33視点それぞれで中心と35本の光線を調べ、手前の壁で塞がれた視点は0。水ための底からの中心線は屋外に抜けた。
- 家と牢で戸を各111段階に回し、戸枠・床との干渉を頂点で確認。家は81°、牢は閂を外して90°とした開口の各91位置で通過寸法を確認した。木型の手から相手の面までの最短標本距離は杯0、ふたの取っ手0.388mm、袋のひも0.008mm。
- 33枚はいずれも1600×900。2倍で見比べ、牢の天井際の光漏れ、板目に隠れた紙、麦粒の白飛び、天板の溝にかかった指輪などを修正した。

**弱い所を影響の大きい順に示す。**

1. 6問の採点機能を確認した。初見の第三者が6か所を言い分けられるかは未測定。特に中庭と宮殿には似た彩色の柱がある。
2. 紀元前1880年を造形の基準にした。間取り、びん形の穴の寸法、倉の口や器の形、字の配置は推定。実在遺構の測量復元には使えない。
3. 木型は静止時の寸法を調べるもの。荷重や指の圧力による布の変形、全表面の食い込み、動作中の衝突は未検証。銀の反射、遠景、ヤシの葉の形も簡略化した。
