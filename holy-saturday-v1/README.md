# 戸を閉じた町と静かな室内

人を入れずに使える5つの空間。`assets` の GLB を原寸で読み込みます。制作時の X は東、Y は北、Z は上、単位は m。glTF へは (x,z,−y) に変換済みです。自動の原点移動、床合わせ、正規化を切ります。別の空間どうしを原点に重ねる必要はありません。

|ファイル|場所|作例の組|
|---|---|---|
|lane.glb|店が並ぶ坂。閉店途中から窓際の灯が並ぶ時刻へ|shops-evening、shops-blue、窓の寄り stall-blue|
|room.glb|内側のかんぬき、空席、手を付けていない食事|meal-start、meal-late、戸の latch-start、卓上の lamp-late|
|tomb.glb|閉じた石、封とひも、交代用の腰掛け、火床|garden-day、garden-blue、garden-start、封の stamp-start|
|herbs_board.glb|乳鉢、樹脂、布袋と香油の容器|mix-start、mix-late、mortar-start|
|hill.glb|東から見る丘と列柱|ridge-morning、ridge-day、ridge-evening、ridge-blue|

single-late は器具の確認用に油灯だけを置きました。星と空、太陽、霞は描画側の機能です。GLB の点光源は KHR_lights_punctual を使います。坂の基本姿勢は全て閉、庭は封を付けた状態です。

## 動かす

|ノード|扱い|
|---|---|
|barred、bolt|戸の原点は左の軸。先にかんぬき bolt を上に0.16 m持ち上げ、室内へ外してから戸を回します。受け金具は sockets に残ります|
|Shutter-番号-方位|店の左右の戸板を別々に縦軸で回します。開きかけの3枚の向きは show.py を参照|
|Lamp-番号|本体、炎、光源をまとめて移動します。消灯は子の flame と wick の両方をオフにします|
|Wheel、Cord、Seal|封とひもを外してから円盤を転がします。閉じた中心は glTF で (0.1505,0.650,0)。開く時は Z を +1.36 m、X軸の相対回転を +1.36/0.75 rad。原点は車軸です|

[各軸の制作座標](origins.csv)・[位置合わせと資料](SOURCES.md)・[修正](直し方.md)

## 再生成

このフォルダで実行。Python 3.12、NumPy 2.3.5、SciPy 1.17、Pillow 13、C++17、OpenMP と Embree 4 の開発用ヘッダ・共有ライブラリを使用。実行中の通信はありません。再生成すると同名の出力を置き換えます。

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
make
python build.py
python verify.py
python show.py
python verify_stills.py
```

単独の確認は `python show.py garden-blue stamp-start --width 960 --aa 1 --folder work`。各札の呼出しは例として `from places import room,ground`、`s=room(seed=16)`、`ground('room',0.161,0.796)`。床高は各印の歩行面、seat の高さは座面です。レンズは横36 mm換算。光の方向は札の先頭時刻、発光点は基本姿勢です。

## 実測

5ファイルで glTF Validator のエラー・警告0。Blenderで107オブジェクトと16灯を読み戻しました。最大7.01 MB。実データで札を呼び、身長1.70 mの立位を座面上を含む16か所で照合。左右各足6点の最大誤差5.06 mm未満、胴の線分は障害物に接触せず、10視点で画面中央と周囲8方向が手前で塞がれないことを確認しました。[実測表](tests.csv) 参照。

5組と細部で合計19枚、各1920 × 1080。夜空の上325行で RGB の最小値が169を超える連結領域は3つ、中心は (1220,64)、(197,91)、(780,169) 付近です。

## 残る弱さ

1. 初見の人が感じた印象は未調査です。空席や閉じた戸が静けさとして伝わるかは未確認です。
2. 円盤式の閉塞、封の形、見張りの場所は設計例です。遠景の星は時刻を示す目印で天体の位置を再現していません。
3. 丘の屋根と植生は遠景専用です。火は静止した形で、揺れや煙はありません。
