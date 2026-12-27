# いまの暮らしの場所

[静止画61枚と採点ページ](preview/modern-places-v1.zip)　[資料と寸法](SOURCES.md)　[検査と弱点](CHECKS.md)　[直し方](直し方.md)

ZIPを展開して `index.html` を開く。最初は場所を伏せた全体像50枚がランダムに出る。1〜10点を選ぶと最後に集計される。採点せずに見るには「全画像」を押す。夜の人形5枚と近景6枚もここにある。画像上のクリックでその位置を2倍にできる。外部通信なし。採点者による実測結果はまだない。

## 一つずつ使う

[models](models) の同名GLBを一つ読み込む。立体は独立しており、教会は内部と通りを一体にした。窓を通した反射や時刻ごとの照明には下の描画コマンドを使う。静止した閉じた扉、消灯した機器、文字のない本や紙を配置している。

|GLBの名前|内容|代表的な視点|
|---|---|---|
|north, south, west|同じ寝具、枕元の電話、霜を3方向に配置|north_a、north_phone、south_b、west_a|
|dining|食卓、流し、夜の窓の映り込み|dining_a、dining_self|
|corridor, lounge, recovery|廊下、待合、病室|corridor_b、lounge_a、recovery_b|
|stone, timber, brick, concrete|石、木、れんが、現代の教会|末尾の _a は夕景、_porch は戸口、_b と _pew は内部|
|cemetery, memorial|墓地と葬儀の部屋|cemetery_b、memorial_a|
|sedan|左ハンドル車、結露、雨筋|sedan_a、sedan_rain|
|office, classroom, library, bus|机、教室、書棚と閲覧席、市内バス|office_a、classroom_a、library_b、bus_a|
|coast, meadow, yard|浜、草地のベンチ、家の前の白い柵|coast_a、meadow_b、yard_a|

各場所に [src](src) の `名前.part.json` が対応する。モジュールの基準は札のあるディレクトリ。入力と札はメートル単位の XYZ、+Zが上。角度は -Y を正面に +Z 回りの度数、180度で +Y。着席欄の第3要素は座面の高さ。GLBの軸では (X, Z, −Y)。視点は撮像幅36mm。札の光の向きは先頭時刻の基準方向。時刻別の値は [views.py](src/views.py)、灯具の位置、出力、RGB、半径、間接光係数は `models/名前.json` の `lamps` にある。そこにある `small` はGLB内の小物のノード名。大きさには写り込む背景も含む。

`ground` は指定位置付近の仕上げ床、車だけ `carpet` で足元を切り替える。どちらも敷地全域の高さ検索には使わない。札にある席は人形を配置できることを確認した席。荷物や掛布の上は避けてある。`scale.glb` は照明を測るための人形で、場所本体には含めていない。

## 描画と作り直し

Linux x86-64、Python 3.12、G++、make、Embree 4の開発用ヘッダーと共有ライブラリで動作確認。Debian 13 では make、g++、libembree-dev を用意する。形式検査のみ Node.js が要る。このフォルダで実行する。

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE
make
python src/render.py --width 720 --samples 3 --ao 4 --out out/test north_a dining_self sedan_a
```

同梱GLBだけで試せる。すべて再生成する場合は次の順で行う。チェックはGLBから位置と法線を読み戻し、札から関数を呼び、生成結果と突き合わせる。表示用JPEGと測定用マスクは `out/final` に置く。

```sh
python src/materials.py
python src/build.py
python src/check.py
python src/arrangement.py
npm install --no-save --no-package-lock gltf-validator@2.0.0-dev.3.10
node validate.cjs
python src/render.py --out out/final --width 1440 --samples 5 --ao 7
python src/package.py
```
