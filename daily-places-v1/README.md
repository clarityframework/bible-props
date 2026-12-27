# 町の暮らし

[見本 ZIP](preview/daily-places-v1.zip) ｜ [資料・寸法](SOURCES.md) ｜ [検査](検査.md) ｜ [弱い所](弱い所.md) ｜ [直し方](直し方.md)

1世紀のユダヤ [judea](assets/judea/)、1〜3世紀のローマ都市 [roman](assets/roman/)、7世紀の東ローマ [east](assets/east/) の3設定。実在する特定の家を復元したものではありません。都市を比較しやすいように骨組みを共通にし、主に壁、屋根、窓、道具を替えています。

|ファイル名|見どころ|
|---|---|
|market|4つの店。道側から順に見るとパン、果物、布、両替。手前に広い通路|
|inn|二階回廊と外階段、荷車、荷を背負った動物2頭|
|meal|二階の低い食卓、敷物、クッションと灯台。roman は寝台、窓外に町|
|house|20人分の敷物、手紙を広げた小机、戸口の向こうの庭|
|villa|列柱と水盤、別々に並べたモザイク片、書斎、金貨箱|
|roof|低い壁と干し布。夕方の屋並み|
|joiner / tent / potter|大工の作業台、天幕を縫う場所、ろくろと器|

## 開き方

ZIP を展開し、index.html を開くと最初に名前を伏せた4枚が出ます。時代別の各段に2方向ずつ、別の段に灯火の夜4枚、接写6枚、視線の検査5枚があります。採点は端末内だけで動きます。

GLB は Blender の「ファイル → インポート → glTF 2.0」で開きます。長さは m。静止画用の部品をまとめたモデルです。石、木などの色と法線の画像は埋め込みで、照明、炎、確認用人形は含めていません。昼夜の描画に同じ形を使い、夜は灯芯にだけ炎と点光源を追加します。

同名 JSON の配列は制作座標で +Z が上、+Y が奥。GLB 座標は (x,z,-y)。views と detail は視点、注視点、水平画角（度）。lamps は炎中心。cushions は20か所の敷物上の位置で、クッションのふくらみを見て腰を合わせます。walk は通行領域 [最小x,最大x,最小y,最大y]、group は15人の検査配置の中心。reports/時代/場所.json は全員の顔と両手を確認できたカメラの一覧です。画角は16対9。確認用人形は audit.py の group で追加できます。

## 再生成

Linux x86-64、Python 3.13.5、NumPy 2.5.5、SciPy 1.18.1、Pillow 13.0.0 で確認。GLB 作成のみなら最初の4行まで。作業場所はこのディレクトリ。出力先には未使用の場所を指定してください。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy scipy pillow
python build.py --place market --era east --seed 57 --out out/rebuild
```

`--place` と `--era` は上表のキーで、省略すると全種類です。ファイル単位で上書きせず停止します。画像と視線検査は C++17、OpenMP、Embree 4 のヘッダーと共有ライブラリ、make が必要です。

```sh
make -j2
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
python render.py out/sample --place meal --era east
python render.py out/full
python audit.py
python periods.py
python booklet.py out/full
```

必要なら `make CPPFLAGS=-I/path/to/include EMBREE=-lembree4`。render.py は形をコードから再生成します。--width 1920、--aa 1、--rays 12 が標準。--aa 2 は各画素を縦横2個ずつで計算します。audit.py と periods.py は assets の完成品を読み、reports を更新します。booklet.py は全景が揃ったフォルダを使います。
