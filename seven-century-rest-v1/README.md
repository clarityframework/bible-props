# 都の部屋と門、山のとりで、二階の集会室

[見本をまとめて開く ZIP](preview/seven-century-rest-v1.zip) を展開し、`compare.html` をブラウザーで開く。最初は場所名を伏せた3問。右上のボタンで全26枚を閲覧できる。画像を押すとその位置を中心に2倍表示。端末の外には何も送らない。

|全景|場所|モデル|部品の札|初期角|立つ位置・席|
|---|---|---|---|---:|---:|
|01a・b|皇帝の仕事部屋|[study](models/study.glb)|[札](src/study.part.json)|0°|3・1|
|02a・b|牢と戸前の廊下|[prison](models/prison.glb)|[札](src/prison.part.json)|0°|3・3|
|03a・b|都の門外|[gate](models/gate.glb)|[札](src/gate.part.json)|102°|4・2|
|04a・b|海門と船着き場|[quay](models/quay.glb)|[札](src/quay.part.json)|96°|4・2|
|05a・b・c|山のとりで|[citadel](models/citadel.glb)|[札](src/citadel.part.json)|0°|3・2|
|06a・b|夕方の戸口|[entry](models/entry.glb)|[札](src/entry.part.json)|105°|4・2|
|07a・b|二階の集会室|[loft](models/loft.glb)|[札](src/loft.part.json)|0°|3・13|

`l1`～`l4` は執務机、廊下、戸口、二階を油灯だけで照らした。先頭が英小文字の L。`z1`～`z7` は表の順に細部を寄って撮ったもの。`z6` は戸を閉じる別設定。二階だけは1世紀、ほかは7世紀を想定。時代と推定の境界は [資料の表](SOURCES.md)、検査方法と制約は [検査結果](CHECKS.md)、編集は [直し方](直し方.md) を参照。

## そのまま使う

GLB はテクスチャ入り。Blender で glTF 2.0 として読み込む。1単位は1m。上は +Z、正面から奥が +Y、右が +X。屋内の窓は +Y 側。使用する床が Z = 0 付近で、実際の凹凸は `ground(x,y)` で得られる。二階は上の床が0、街路が約 −3.16。glTF 内部の座標は (x, z, −y)。

`stand` は [x, y, 向き]、`seat` は [x, y, 座面高, 向き]。向きは −Y を0度とし、上から反時計回りに測る。90度は +X。座面高は腰が接する面の絶対高さ。足は前方約43cm。位置ごとの利用を想定し、扉の開閉範囲には人を残さない。`size_m` は背景を含めた外接幅、奥行、高さ。`views` は既定の戸で使える視点。焦点距離は横幅36mmの画面に対する値。太陽ベクトルは面から光源への向き。灯は芯の上の発光点。

`Leaf_Door` または2個の `Leaf_Gate` で始まるノードの原点が各蝶番にある。絶対の開き角を 0～110° にして、ノードの `extras.hand` を掛けた値をローカルZ回転にする。glTF 座標のままなら Y 回転。右側の扉は負の角度。両開きの門は左右の扉を一緒に動かす。

## 再生成と検査

この README があるフォルダを作業場所にする。Python 3.12、Linux、g++、OpenMP、Embree 4 の開発用ヘッダーと共有ライブラリ、Node.js で確認した。モデルの閲覧と `export.py` にはビルド環境は不要。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make
python src/check.py
python src/motion_test.py
npm install --prefix work --no-save gltf-validator@2.0.0-dev.3.10
NODE_PATH="$PWD/work/node_modules" node validate.cjs models
NODE_PATH="$PWD/work/node_modules" node validate.cjs out
```

Embree のヘッダーが別の場所にあるときは `make CPPFLAGS=-I/opt/embree/include EMBREE="-L/opt/embree/lib -lembree4"` のように実際の位置を渡す。動的ライブラリの探索先も合わせる。

```sh
# モデルはそのままで、指定したカメラと光を追加する
python src/export.py 01a 02b 04a l2
python src/export.py --swing 06a 07a

# 札から呼ぶ場合と同じ関数で、戸を65度にして保存する
mkdir -p out
PYTHONPATH=src python -c "import places,pathlib; p=places.entry(door=65); print(p.ground(-.54,-3.889)); p.write(pathlib.Path('out/entry65.glb'))"

# 材質と全モデルと札の再生成。手元の同名ファイルを上書きする
python src/materials.py
python src/mosaic.py
python src/build.py
python src/check.py
python src/motion_test.py

# 細部の試し撮り、全画像、確認用 ZIP
python src/render.py --width 768 --samples 2 --ao 4 --out work/test 01a 05a z1
python src/render.py --width 1920 --samples 5 --ao 6
python src/preview.py
```

カメラ付き GLB は `out/` に出る。`--swing` は閉→開→閉を4秒、24fpsで記録する。追加しない場合は初期角で静止する。単体 GLB にある光は油灯のみ、屋外では閲覧側の照明が必要。書き出し版は太陽と灯を glTF の点光源・平行光で渡し、背景色や環境光、露出、山の霧の値をシーンの `extras` に置く。これらの値や水面への反射、近くの石の照り返しを同じように表現するには同梱の CPU 描画を使う。画像ごとに設定を変えるため、編集ソフトの標準表示と見本の色は異なる。
