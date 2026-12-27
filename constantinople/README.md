# コンスタンティノープル、7世紀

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

### 作り直す

リポジトリ全体を取得し、この README がある `constantinople` から実行する。親フォルダの `export.py` と `src/studio.py` も使う。Python 3.13、Blender の Python パッケージ、CPU 4 スレッドで確認した。以下は Linux の例。撮影コードは独立した Python プロセスで実行する。起動時に空のシーンを読み込む。

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python build.py cell
python audit.py cell
python render.py cell --shots shoulder_morning --save cell-morning.blend
python render.py cell --shots page_noon --width 960 --samples 4 --out test
python render.py cell --out output/cell
python proof.py cell output/cell --crops output/zoom
```

- `build.py` は GLB と `maps` を上書きする。元のファイルのまま使う場合は生成を飛ばす。色は sRGB、法線は非カラーで接線空間。法線マップは高精細な起伏と軽量化した面の差から求めた。JPEG と同じデータを GLB にも格納している。
- `render.py` は GLB を読み込んで撮影する。直接開いた GLB に灯りやカメラは含まれない。`--save` を使うと指定の光とカメラを含む編集可能な Blender ファイルを作れる。光を変える場合は `--shots` の最後を変える。
- 4視点は `shoulder`（座る人の後ろ）、`side`（横）、`page`（ページ）、`door`（戸口）。光は `morning`、`noon`、`moon`。たとえば `--shots page_morning page_noon page_moon`。接写は `grain_morning`（ペン）、`folio_morning`（筆画）、`lamp_morning`、`sill_morning`、`wood_morning`（戸棚）。目の位置、注視点、焦点距離は `render.py` の CELL で変えられる。
- 夜の光源は窓外の月を想定した。戸口の外に遮光面を置く。窓からの散乱光と床・壁からの反射は面光源で近似し、夜は同じ月の色に合わせる。室内の灯は全時間帯で消灯。光源名 Sun は Blender の平行光の種別を表す。
- `proof.py` は暗部の階調をわずかに持ち上げ、月夜は青みを残して明部を抑え、JPEG と別ファイルの 1.70 m 比較図を保存する。`--crops` で 3840 × 2160 の検査用画像も作る。数値比較のための人影は、床の上から頭頂までの位置を同じカメラで透視投影した線画。

### 葉の影

C++17 対応の g++、FFmpeg（libx264）を用意し、次のコマンドを実行する。中間画像は再利用されるので、光や机を変えた場合は出力先も変える。

```sh
python movie.py output/motion
```

`output/motion/olive.mp4` は 1920 × 1080、24 fps、96コマ、4秒、音声なし。視点は固定。GLB の葉を風でたわませ、光の向きに投影した遮蔽を毎コマ作る。ページ、机、つぼなどの三角形から画素ごとの受光位置を計算し、直射ありと直射なしの2枚の Cycles 出力を合成する。枝は静止させている。

### 見本の開き方

ZIP を展開して `review.html` をブラウザーで開く。光の切替、視点の切替、クリックした位置の2倍表示ができる。通信は不要。撮影用の JPEG は `cell/views`。身長の比較図には `scale_170cm` と付けた。ZIP を再生成するには `python pack.py cell-preview.zip cell` を実行する。

### 参照元

[城門の基点 bda2b02](https://github.com/clarityframework/bible-props/tree/bda2b02f3819c02a1654e8357d9ecf969e437402) から分岐した。城門本体のデータはこのフォルダの外に残している。全ての素材はコードで生成した。資料に挙げたページの画像は素材に使用していない。
