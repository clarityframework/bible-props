# 祈りと式の場　24例

`models/roll.glb` で会堂だけを開ける。`models/people-roll.glb` を同じ原点・倍率で重ねると朗読の列が戻る。どちらもシーン0が通常用、1は補助席を含む20人用。共通ノードがあるため同じ番号を片方ずつ使う。外部ファイルは不要。人の差し替えでは同じ P 番号をまとめて非表示にする。S 番号は腰掛け。

| 種類 | ファイルの幹 |
|---|---|
| 洗礼 | stream 川、basin 家の水槽、octagon 八角堂、font 現代の盤 |
| パンと杯 | supper 低い卓、homecup 家の卓、altar 祭壇、plain 近世の卓、todaycup 現代の卓 |
| 礼拝 | gather 起立、office 時課、prayer ひざまずき、pews 着席 |
| 葬り | linen 岩棚、niche 地下墓、cloister 修道院、cemetery 現代の墓域 |
| 結婚 | feast 食卓、porch 戸口、vows 堂内 |
| 朗読 | roll 会堂、refectory 食堂、pulpit 説教壇、family 家庭 |

`layouts/` の同名JSONに役、姿勢、位置、通常表示、座面、灯、手順がある。姿は静止例。式の順序は `sequence` で読む。単位はm、Z上、向きは＋Xから＋Yへ反時計回りの度。GLB上は (X,Z,−Y)。`planting.csv` の132行は木を追加するための幹の根元と目安の高さ。屋外に木の形状は入れていない。

## 生成と呼び出し

Linux、Python 3.12、C++17、OpenMP、Embree 4 のヘッダーと共有ライブラリを使用。`compile.sh` は libembree4.so.4 をリンクする。以下はこのフォルダで実行する。モデルをそのまま使う場合は生成不要。

~~~sh
python -m pip install -r requirements.txt
sh compile.sh
python -c 'from assembly import make; p=make("basin"); print(p["files"],p["stand"],p["sequence"])'
python cards.py
~~~

`assembly-*.part.json` から1場面ずつ呼ぶ。`ground(x,y)` は直前に開いた場面の歩行面。床目地の実測は supports.csv を参照。`stand` は通常の立位、`seat` は座面高を含む。低い卓の前には差し替え用の空きを1か所設けた。

~~~sh
mkdir -p textures
python src/surface.py
python build.py --baseline
python build.py
python audit.py
python cards.py --make
python verify.py
npm install --no-save gltf-validator
node validate.cjs
OMP_NUM_THREADS=4 python compare.py
~~~

`work/stills` に1440×810の画像ができる。末尾 -a は旧版、-b は新版でカメラと時間帯は共通。relief は戸の上、grave は板と墓穴、light は魚の窓。A〜F は同じ視点・同じ昼光で人を外した室内。最初にこの6枚だけを見て古い順に並べ、[資料](資料.md)と照合する。`python compare.py porch pulpit` で対象を絞れる。

## 検査

| 表 | 内容 |
|---|---|
| changes.csv | 全24例で変更対象外のプリミティブ数、頂点数、面数と外寸を各版で比較。世界座標・面インデックス・表示区分も一致。全480人の位置、座面、式順は同じ |
| rooms.csv | 室内20例で各4,896本の光線がすべて室内に当たった。色ガラス7例で各2,304片、辺は63.43〜122.82mm。床の標本から窓へ届く本数を併記 |
| objects.csv、collisions.csv | GLBの範囲と20人配置での交差。人同士は各190組。人と固形物を含め交差0。水面は別集計 |
| supports.csv、cast_check.csv、sight.csv | 札から呼び出し、身長1.70mの立位・座位248例で足元のずれ最大3.99mm未満。人物自身の接地も別計測。全48視点で対象に到達 |

さらにGLB 48点の検証でエラー・警告とも0。Blender 4.3.2で全点を個別に読み込んだ。共通基準の椅子も描画と検査を実施した。

## 弱い所

1. 室内の年代順を初見の二人が判別する試験は未実施。特に中世と現代では魚の図柄を共用している。
2. 鉛線の隙間と床の色光は付属描画器で調整した。一般のGLB表示器では色光を別に設定する必要がある。窓に屋外への通り抜けはない。
3. 洗礼堂の背面には撮影用の前室がある。屋外の遠景は幹を差し込む前で空きが多い。接写では葉の彫りや衣服の角が見える。

変更のしかたは[直し方](直し方.md)、資料の範囲は[資料](資料.md)を参照。
