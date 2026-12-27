# 小さな家の四つの光

![寝室の窓から差し込む葉の影](preview/bed_night.jpg)

[画像17枚と4秒の動画](preview/modern-home-v1.zip) ・ [作り直しと調整](直し方.md) ・ [寸法、検査と秒数](CHECKS.md)

## 立体の組み立て

4つのGLBを同じシーンに、位置と倍率を変えずに読み込む。1単位は1m。各部品は共通の戸口と床の座標を持つ。隣の区画と共用する壁や外装は1回だけ収録した。

|ファイル|中身|
|---|---|
|[Bedroom.glb](Bedroom.glb)|寝室、ベッド、めくれた掛け布団、上着、椅子、寝室と玄関の仕切り、西窓とカーテン|
|[Hall.glb](Hall.glb)|玄関、玄関の戸、棚、鍵、敷物、壁掛け、玄関と台所の仕切り|
|[Kitchen.glb](Kitchen.glb)|台所、流し、皿とコップ、やかん、窓の霜と鉢植え、温度計、紙のカレンダー|
|[Outside.glb](Outside.glb)|外装、屋根、郵便受け、道、低いさく、木、草、車と周囲の外観|

- 各ファイルに色と接空間法線の画像を埋め込んだ。色はsRGBで読み、頂点色を掛ける。法線は非カラー。元画像は `maps/` にある。
- `places.json` に立位7点とベッドの座位1点がある。`part` は支持面、`point_m` は足元か座面、`forward` は正面方向。生成コードとBlenderではZが上、Yが奥。GLBに直に合わせる場合は `(x,y,z) → (x,z,-y)` とする。
- 玄関の戸は `EntryDoor`。回転の中心は左の蝶番にある。閉じた状態からBlenderのZ軸またはglTFのY軸で正に86度回すと、玄関の内側へ開く。窓と取っ手も同時に動く。
- GLBは静止した形と材質。照明、視点、人型、葉の揺れは描画時に加える。小窓、折り返した布、結晶などの差が見える距離での使用を想定している。

## Blenderで編集する

Blender 4.3.2で確認。ルートで次のコマンドを実行すると、読み込み、照明とカメラの設定、保存を行う。新規のバックグラウンド処理で実行する。同じ名前の出力は上書きされる。

```sh
blender -b --factory-startup --python-exit-code 1 --python src/stage_blender.py -- sway_night
blender -b --factory-startup --python-exit-code 1 --python src/stage_blender.py -- door_1830
```

`out/sway_night.blend` は1〜96コマ、24fpsのシェイプキーで枝が動く。`out/door_1830.blend` は戸を開いた夕方の玄関。最後の引数を `bed_night`、`wake_0400`、`sink_0510`、`entry_1830` に替えると各室の照明に切り替わる。Blenderの照明は編集の出発点で、反射や色の計算は下のCPU版と異なる。

## 配布画像と同じ描画

Debian 13、Python 3.12、G++ 14、Embree 4、FFmpegで確認。ビルドには `make g++ libembree-dev`、動画と検査には `ffmpeg`（libx264とffprobeを含む）が必要。画面やGPUは使わない。

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1
make
python src/render.py --width 640 --samples 3 --ao 5 --out out/small bed_night wake_0400
python src/render.py --samples 6 --ao 9
python src/film.py
python src/check.py
python src/pack.py
```

視点名の末尾が照明を表す。`night` は消灯した寝室への白い外灯、`0400` は電話と台からの反射、`0510` は日の出前の空と窓、`1830` は玄関の暖色灯。全視点と焦点距離は [src/views.py](src/views.py) にある。寸法比較用の3視点だけに身長1.70mの目安が入る。

画像と立体の再生成には `python src/materials.py`、続けて `python src/build.py` を使う。形式検査にはNode.jsも使う。

```sh
npm install --no-save --no-package-lock gltf-validator@2.0.0-dev.3.10
node validate.cjs
```

## 素材の出どころ

|範囲|生成元|条件|
|---|---|---|
|部屋、家具、小物、植物、車、寸法用人型|[src/](src/) の数式とメッシュ生成処理|すべてコードで生成。外部のモデルや商標は含まない。|
|布、霜、木、しっくい、地面、塗装面|[src/materials.py](src/materials.py) の周期的な模様と高さ場|写真、スキャン、既製のテクスチャは使用していない。|
|動き、影、静止画|自作の枝の変位とレイによる遮蔽の計算|外部映像、人物記録、音源なし。|

車は外観用で、布は静止した形状。窓やコップの透過、電話の照り返しは近似している。制約はZIPの `README.txt` に詳しく記載した。

室内の明暗の比較に、[美術館の公開作品 1915.682](https://clevelandart.org/art/1915.682) を目視した。公開条件はCC0。画像の抽出や取り込みは行っていない。
