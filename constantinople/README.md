# コンスタンティノープル、7世紀

[書く部屋の検査・秒数](cell/CHECKS.md) ・ [会議広間の検査・秒数](hall/CHECKS.md) ・ [人物用の席座標](hall/seats.json)

### カメラと照明を含む Blender 版

撮影用のファイルでは、右上のシーン欄で書く部屋の `01  morning`（朝）、`02  noon`（昼）、`03  moon`（月夜）を切り替えられる。物とカメラを3シーンで共有しているので、机を動かすと全時間帯に反映される。広間は `01  white` の1シーン。各室とも「シーンプロパティ → カメラ」で最初の4台から基本視点を、後の5台から接写を選ぶ。初期画面は作業用表示。F12 で照明を反映して撮影する。

両ファイルともテクスチャを内蔵した。カメラの切り替えと葉の動きはタイムラインに焼き込んでいない。見本の色調、広間の光の筋、葉の影の動画は下記の仕上げ処理で作成する。大きな編集用ファイルは見本 ZIP には含めず、リポジトリでは `filming.py` から作り直せるようにした。

## 修道士の書く部屋

[Cell.glb](cell/Cell.glb) を Blender の「ファイル → インポート → glTF 2.0」で開く。テクスチャは内蔵している。単位は m。glTF は Y が上で、Blender に読み込むと Z が上、窓は +Y 側。床の基準面は Z = 0。実際の板や敷石の表面には小さな凹凸がある。

[朝の部屋](cell/views/door_morning.jpg) ・ [机の横から見た昼](cell/views/side_noon.jpg) ・ [月夜](cell/views/door_moon.jpg) ・ [羊皮紙と葦ペン](cell/views/page_morning.jpg) ・ [4秒の葉影](cell/olive.mp4) ・ [出典と寸法](cell/SOURCES.md) ・ [実測時間と検査](cell/CHECKS.md)

|種類|GLB の部品名|
|---|---|
|躯体|Wall / Floor / Ceiling / Door_frame|
|窓と左右の戸|Window / Window_shutter_L / Window_shutter_R|
|家具|Desk / Stool / Book_cupboard / Stored_codices|
|筆記用具|Book / Reed_pen / Inkwell|
|器|Clay_lamp / Water_jug|
|背景と土ぼこり|Olive_wood / Olive_leaves / Ground_outside / Dust|

机の正面は −Y。腰掛けの座面中心はおよそ (−0.132, 0.157, 0.440)。開いた本の背の中央は (−0.117, 0.791, 0.757) を基準にしている。カメラは人物の位置を避けており、人物は入っていない。両戸を回すときは 3D カーソルを左 (−0.894, 1.504, 1.48)、右 (0.134, 1.504, 1.48) に置き、そこを中心にワールド Z 軸で回す。全メッシュの原点は共通。別の物を動かす際は先に「原点をジオメトリへ」を使える。

## 宮殿の会議広間

[Hall.glb](hall/Hall.glb) ・ [入口から](hall/views/entry_white.jpg) ・ [丸天井](hall/views/dome_white.jpg) ・ [席の輪](hall/views/circle_white.jpg) ・ [皇帝席の後ろから](hall/views/imperial_white.jpg) ・ [福音書の接写](hall/views/gospel_white.jpg) ・ [出典と寸法](hall/SOURCES.md) ・ [実測時間と検査](hall/CHECKS.md)

会場遺構の正確な平面は分かっていない。八角形の列柱と16の高窓を持つ撮影用の案にした。人物は入れていない。床中央の福音書の真下を原点とする。Blender で上は +Z、入口は −Y、皇帝席が +Y、入口から見て左が −X。

|種類|GLB の部品名|
|---|---|
|壁と入口、床、丸天井、高窓|Wall / Floor / Ceiling / Window|
|色大理石の列柱、アーチ|Marble_columns / Arcades|
|司教席|Seat_L1_01 〜 Seat_L3_16、Seat_R1_01 〜 Seat_R3_16 の80部品|
|中央の台、覆い布、福音書|Gospel_stand / Stand_cloth / Gospel|
|奥の壇、皇帝席|Imperial_dais / Imperial_seat|

### 司教役を置く

[seats.json](hall/seats.json) の各要素が1席に対応する。L と R は入口から見た左右。列は内側から 1、2、3。各列で奥から入口へ順に番号を振った。数値は Blender のワールド座標。glTF の座標に直接渡す場合は (x, y, z) を (x, z, −y) に直す。

- `node` は GLB の部品名。`seat_center_m` は腰を置くための座面上の基準点（m）、`forward` は正面の単位ベクトル。椅子のメッシュの原点は部屋の原点と共通なので、この基準点を使う。
- 人物の正面が −Y で +Z が上なら、`rotation_z_radians` をワールド Z 回転に使う。人物の腰の原点と座面が触れる位置との差は各モデルに合わせる。皇帝席の座布上面は約 (0, 7.16, 1.075)、正面は −Y。
- 4視点は `entry_white`（入口）、`dome_white`（見上げ）、`circle_white`（俯瞰）、`imperial_white`（皇帝席の後ろ）。接写は `gospel_white`、`seats_white`、`column_white`、`throne_white`、`light_white`。カメラの位置は `hall_light.py` の VIEWS を参照。

## 作り直す

リポジトリ全体を取得し、この README がある `constantinople` から実行する。親フォルダの `export.py` と `src/studio.py` も使う。Python 3.13、Blender の Python パッケージ、CPU 4 スレッドで確認した。以下は Linux の例。撮影コードは独立した Python プロセスで実行する。起動時に空のシーンを読み込む。広間の光の仕上げには OpenMP 対応の g++ が必要。

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python build.py cell
python audit.py cell
python render.py cell --shots shoulder_morning --save cell-morning.blend
python render.py cell --shots page_noon --width 960 --samples 4 --out test
python render.py cell --out output/cell
python render.py cell --out output/cell --samples 5 --shots lamp_morning
python proof.py cell output/cell --crops output/zoom-cell

python build.py hall
python audit.py hall
python render.py hall --shots entry_white --save hall-daylight.blend
python render.py hall --out output/hall
python proof.py hall output/hall --crops output/zoom-hall

python filming.py cell output/Cell.blend
python filming.py hall output/Hall.blend
```

- `build.py` は GLB と `maps` を上書きする。元のファイルのまま使う場合は生成を飛ばす。色は sRGB、法線は非カラーで接線空間。法線マップは高精細な起伏と軽量化した面の差から求めた。JPEG と同じデータを GLB にも格納している。
- `render.py` は GLB を読み込んで撮影する。直接開いた GLB に灯りやカメラは含まれない。`--save` を使うと指定の光とカメラを含む編集可能な Blender ファイルを作れる。光を変える場合は `--shots` の最後を変える。
- 書く部屋の4視点は `shoulder`（座る人の後ろ）、`side`（横）、`page`（ページ）、`door`（戸口）。光は `morning`、`noon`、`moon`。たとえば `--shots page_morning page_noon page_moon`。接写は `grain_morning`（ペン）、`folio_morning`（筆画）、`lamp_morning`、`sill_morning`、`wood_morning`（戸棚）。目の位置、注視点、焦点距離は `render.py` の CELL で変えられる。
- 夜の光源は窓外の月を想定した。戸口の外に遮光面を置く。窓からの散乱光と床・壁からの反射は面光源で近似し、夜は同じ月の色に合わせる。室内の灯は全時間帯で消灯。光源名 Sun は Blender の平行光の種別を表す。
- `proof.py` は暗部の階調をわずかに持ち上げ、月夜は青みを残して明部を抑え、JPEG と別ファイルの 1.70 m 比較図を保存する。`--crops` で 3840 × 2160 の検査用画像も作る。数値比較のための人影は、床の上から頭頂までの位置を同じカメラで透視投影した線画。

広間の白い光は平行光と天空光を基に、開口と石材からの反射を面光源で補った。JPEG では、遠景の細い線をわずかに強調した後、16窓の内外の縁とカメラから見た最初の面までの距離から光の筋を計算する。散乱成分は `daylight.py` と `src/daylight.cpp` で後から加えるので、GLB や Blender の生のレンダーには含まれない。撮影位置や窓を変える場合は、仕上げ側の投影条件も合わせる。

### 葉の影

C++17 対応の g++、FFmpeg（libx264）を用意し、次のコマンドを実行する。中間画像は再利用されるので、光や机を変えた場合は出力先も変える。

```sh
python movie.py output/motion
```

`output/motion/olive.mp4` は 1920 × 1080、24 fps、96コマ、4秒、音声なし。視点は固定。GLB の葉を風でたわませ、光の向きに投影した遮蔽を毎コマ作る。ページ、机、つぼなどの三角形から画素ごとの受光位置を計算し、直射ありと直射なしの2枚の Cycles 出力を合成する。枝は静止させている。

### 見本の開き方

ZIP を展開して `review.html` をブラウザーで開く。光の切替、視点の切替、クリックした位置の2倍表示ができる。通信は不要。撮影用の JPEG は `cell/views` と `hall/views`。身長の比較図には `scale_170cm` と付けた。動画を作り直した場合は `output/motion/olive.mp4` を `cell/olive.mp4` にコピーする。両室の ZIP を再生成するには `python pack.py Constantinople-7c-v1.zip` を実行する。

### 参照元

[城門の基点 bda2b02](https://github.com/clarityframework/bible-props/tree/bda2b02f3819c02a1654e8357d9ecf969e437402) から分岐した。城門本体のデータはこのフォルダの外に残している。全ての素材はコードで生成した。資料に挙げたページの画像は素材に使用していない。
