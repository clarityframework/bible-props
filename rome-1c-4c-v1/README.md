# ローマの街と部屋　64年・312年

年を選んで1区画ずつ読み込む。10か所を両年分、合計20個の GLB にした。各区画に独自の原点がある。

- [見本 ZIP](preview/rome-1c-4c-v1.zip) を展開し、index.html を開く。街と室内は同じ順で年を切り替えられる。各2枚の40枚に、夜4枚、煙の朝4枚、接写6枚を加えた。画像は1440×810。名前を隠して見分ける場合は最初に test.html を開く。
- [建物と年代](periods.csv)・[銘文](inscriptions.csv)・[参照先と判断](資料.md)・[弱い所](弱い所.md)・[直し方](直し方.md)。
- モデルを使うだけなら models の GLB を直接読み込む。例は [広場64年](models/forum64.glb)と[広場312年](models/forum312.glb)。色・法線・頂点色を収録。照明、空、煙は描画時に計算する。日中の太陽方向と灯火位置は各 *.part.json から取り出せる。

|区画名|含むもの|
|---|---|
|forum|広場、演壇、元老院議場、神殿。312年に三連門|
|insula|石畳、店先、バルコニーの張り出した路地|
|river|川、舟、二連橋、橋面の立ち位置|
|road|街道の分岐、墓、水道。312年に市壁|
|attic・shop|集合住宅の上の小部屋・地上の店|
|hall|大きな邸宅の広間、採光口と雨水池|
|rental・cell|地上の借家・地下の石室|
|arena|64年は大競技場、312年は円形闘技場。外観と入口の通路に限定|

## 試写する

このディレクトリで実行する。Linux x86-64、Python 3.12、g++ で検証。Embree 4 の開発ヘッダーと libembree4.so.4、OpenMP を用意する。Debian 13 では g++、libembree-dev、python3-venv が必要。手元で使う Python の版に合わせて venv を作る。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
sh compile.sh
python3 shoot.py forum64 arena312:entry:2:3 insula64:street:4
```

出力は work に入る。区画名と西暦だけなら scenes 内の既定の画角と時間を使う。コロンの後に画角名、その後に 0 朝、1 昼、2 夕、3 夜、4 火災後の朝を指定できる。[pictures.csv](pictures.csv) に掲載した絵の位置と水平画角を記録した。

```python
import rome
area = rome.make("arena", 312)
x, y, direction_deg = area["stand"][1]
print(area["files"], x, y, area["ground"](x, y), direction_deg)
```

Python と札はメートル、XY が床、Z が上。向きは +X が0度、+Y が90度。GLB は (X, Z, −Y) で Y が上。札の lens は幅36 mm に換算した焦点距離。朝と煙の朝は札の day に含めた。地面の検索は最後に make した区画の立つ階に限る。橋は橋面の高さから探す。別の場所へ切り替える前に座標を取得する。座り位置を規定した部品はない。

## 再生成と検査

```sh
python3 src/surface.py
python3 src/fabric.py
python3 compile_city.py
python3 verify.py --make
python3 verify.py
npm install --no-save --no-package-lock gltf-validator@2.0.0-dev.3.10
node validate.cjs
```

形を変えずに確認するときは最後の verify.py からでよい。Python の最適化オプションは付けない。Node.js は24で確認した。

|記録|結果|
|---|---|
|[models.csv](models.csv)・[validation.csv](validation.csv)|20個、最大11,665,692 B。構文とデータのエラー・警告は0。情報メッセージの件数は表に残した。|
|[periods.csv](periods.csv)・[inscriptions.csv](inscriptions.csv)|26分類について年と実装の組を照合。三連門、市壁、二つの競技施設は GLB 内の名称も照合。碑の文字列、配置数、字高を検査。銘文は接写でも確認した。|
|[stands.csv](stands.csv)|札を読み、指定関数で開いた20区画の54地点に1.70 mの人形を配置。靴の接地点と靴底周辺の計44点、半径30 cm内の上方49点を確認。床との差は最大4.9991 mm。|
|[focus.csv](focus.csv)|53画角の中心線が手前の壁に遮られる例は0。最初の面までの距離と注視距離を記録。4900 m は空を示す。|
|[見分け用画面](preview/rome-1c-4c-v1.zip)|3都市各3枚。ボタン、全問後の集計だけを自動検査。第三者の識別率は未測定。|

## ZIP を作り直す

同じリポジトリの比較用データを取得する。origin がこのリポジトリを指す状態で実行する。検査には unzip が要る。

```sh
python3 previews.py
a=3015fa16e26cba293f3c229fc776138b58266428
b=3c2035ed574aad1b4cf810d1ce3cada27e64e806
git fetch --depth 1 origin "$a" "$b"
git show "$a":jerusalem-1c-v2/preview/jerusalem-1c-v2.zip > work/control.zip
git show "$b":constantinople/hall/views/entry_white.jpg > work/palace.jpg
python3 controls.py work/control.zip work/palace.jpg
python3 pack.py
node check_gallery.cjs
```

pack.py は60画像を開き、内訳、寸法、CRC、25,000,000 B 以内かを確認する。check_gallery.cjs は ZIP の両方のページで画像の対応、年、分類、前後移動と答えの表示を調べる。
