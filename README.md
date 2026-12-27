# エルサレムの石造住宅と中庭

![月明かりの中庭と炭火](preview/court_night.jpg)

[立体を開く](House.glb) ・ [比較画像と接写のZIP](preview/jerusalem-house-1c-v1.zip) ・ [資料と推定寸法](SOURCES.md) ・ [実測と所要時間](CHECKS.md) ・ [直し方](直し方.md)

## 立体を使う

`House.glb` は1単位が1mのglTF 2.0。画像をすべて内蔵している。Blenderでは「ファイル → インポート → glTF 2.0」で開く。各部品の頂点は共通の原点から置いてあるため、位置合わせは不要。

- 原点は中庭の床の中心。Blender、生成コード、JSONでは東が +X、北が +Y、上が +Z。glTFの座標に変換するには `(x, y, z) → (x, z, -y)` とする。
- 断面を見たいときは `Cut_Gate`（門と手前の外壁）、`Cut_Facade`（上階の前壁と建具）、`Cut_Roof`（梁と屋根）を非表示にする。路地や両脇の隣棟も省く場合は [HIDE](src/views.py) の一覧を使う。
- `places.json` は立ち位置26、着座位置43。各項目の `node` は部品、`point_m` は立位の足元または座面の中心、`forward` は正面方向。`rotation_z_radians` は初期正面を −Y とするZ軸回転。階段は `Tread_01` から `Tread_17` へ上る。腰掛けや階段の中心に立てるときは足裏の高さを局所的な凹凸に合わせる。
- `maps/` には色8枚、接空間法線8枚、炭の発光1枚がある。色と発光はsRGB、法線は非カラーとして読む。色には頂点色 `COLOR_0` を乗算。発光には `KHR_materials_emissive_strength` を使う。
- GLB単体は夜の炭と灯芯を含む。空、月、日光、点光源、カメラは次のスクリプトで付ける。灯の位置は `lamps.json`、4つの照明設定とカメラは `src/views.py` にある。

## 時刻や断面を指定してGLBを取り出す

標準のPython 3だけでも、固定カメラ1台と光源を付けたGLBを作れる。リポジトリのルートから実行する。

```sh
python3 src/export.py court_night stone_grey stone_0630 section_0800
```

`out/` に視点と時間の名前で1ファイルずつ保存する。例えば `section_0800.glb` は遮る壁と屋根をファイルから省いた朝の断面になる。元の `House.glb` は変わらない。

光源は `KHR_lights_punctual` を使う。影を表示するには読み込み先の影の設定を有効にする。空の色、環境光、露出倍率はglTFシーンの `extras` に `skyLinearRGB`、`ambientLinearRGB`、`exposureScale` として残す。読み込み先が独自の環境照明を使う場合は明るさや色が変わる。強度は画づくり用の相対値。表示用の人型は含まない。

## Blenderで照明とカメラを付ける

Blender 4.3.2で確認。リポジトリのルートから1行ずつ実行すると、指定の視点と時間を設定したファイルを `out/` に作る。Blender付属のPythonで動く。既存の編集画面は使わない。

```sh
blender -b --factory-startup --python-exit-code 1 --python src/stage_blender.py -- court_night
blender -b --factory-startup --python-exit-code 1 --python src/stage_blender.py -- section_0800
```

最後の引数は「視点名_時間名」。例えば `stone_grey` で夜明け前の石に寄れる。全カメラを登録する。断面と通常の外観を切り替えるときは対応する引数で作り直す。同名の出力は上書きされる。Cyclesでは間接光や色調の計算が異なるため、ZIPと同じ画を得るには次のCPU描画を使う。

|時間名|照明|
|---|---|
|`night`|午前2時半。月、油灯、炭の割れ目と弱い照り返し。|
|`grey`|日の出前。青みのある空、灰をかぶった炭、弱い灯。|
|`0630`|朝6時半。庭の床は日陰。油灯は消えている。|
|`0800`|朝8時。日が炉に届く。|

## 同じ画像を作る

Debian 13、Python 3.12、C++17、OpenMP、Embree 4を使用。GPUや外部の素材は不要。Debianのビルド用パッケージは `make g++ libembree-dev`。下の手順ではリポジトリ直下で仮想環境を使う。

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make
export OPENBLAS_NUM_THREADS=1
python src/check.py
python src/render.py --width 640 --samples 3 --ao 7 --out out/small court_night
python src/render.py --samples 7 --ao 10
python src/pack.py
```

描画はGLBを読み戻し、内蔵画像と `maps/` の一致を確認してから実行する。最後の2行で横1920の画像一式とZIPを作る。上書きを避けたい場合は描画に `--out 別のフォルダ` を付け、梱包を省く。視点名は `court`、`coalyard`、`stairs`、`section`、`seats`、`gate`、`passage`、`scale`、`stone`、`embers`、`basket`、`tread`、`vessel`、`lamp`。視点を複数指定できる。

```sh
python src/render.py --samples 7 --ao 10 stone_night stone_grey stone_0630 stone_0800
```

`scale` の1.70mの人型と `coalyard` の手前の着座用の形は、この描画時だけ加わる。立体ファイルには入っていない。

## 形状や材質を変更する

`python src/materials.py` で材質画像、続いて `python src/build.py` でGLBと配置JSONを再生成する。形だけを変更した場合は後者だけでよい。固定した乱数種を使う。変更後は `python src/check.py` と、Node.jsで次の形式検査を実行する。

```sh
npm install --no-save --no-package-lock gltf-validator@2.0.0-dev.3.10
node validate.cjs
# 時刻別のGLBも書き出した場合
node validate.cjs out/*.glb
# 上記の4例をまとめてBlenderで読み込み検査
blender -b --factory-startup --python-exit-code 1 --python src/check_blender.py
```

上階の使い方や寸法には推定が含まれる。脇の建物と向かいの家は外観用で、室内は作っていない。炭の変化は時刻別の材質切り替え。連続した燃焼の計算は含まない。
