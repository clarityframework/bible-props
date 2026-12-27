# 2隻の帆船と三層の箱舟、石の岸

`models` の4ファイルを原寸で使います。水面は高さ0、glTF は右手系で +Y が上、+X が船首、−Z が左舷。水とカメラは別です。各船には morning、day、storm の揺れが入っています。一度に一つだけを選び、0〜4秒を24 fpsで再生します。帆と縄にはモーフを使います。終点からの折り返しはありません。

|ファイル|特徴|配置の原点|
|---|---|---|
|trader.glb|縞の角帆と先の反った商船、設計長18.6 m|水線、甲板0.82 m|
|grain.glb|主帆と前帆、錨4本、口を結んだ穀物袋84個、設計長36 m|水線、甲板1.84 m|
|box.glb|135 × 22.5 × 13.5 m。三層の通路、飼料・水がめ・はしご、窓列と側面の戸|水線、床高 −4.87、−0.37、4.13 m|
|quay.glb|壺、係留石、低い木箱と石造の家6軒|水面から敷石まで1.409 m|

箱舟は坂板を立てて格納した形です。展開図を作る場合は `src/view.py` の `load('box', landing=True)` を使用。人は静止時の船内座標に置き、水線を表す親 Waterline と一緒に動かします。変換は生成座標 (x,y,z) → glTF (x,z,−y) です。

## 札から使う

生成側は m、Z が上、正の X が向き0°。箱舟は各階の高さが異なるため札を3枚に分けました。`size_m` は索具等を含む静止時の外接寸法です。`ground` は指定層の印の近くで足を置く面を探します。`seat` の z は座面高。任意の海面の高さを求める用途には使えません。レンズは横36 mm換算です。環境を用意した後の例です。

```sh
PYTHONPATH=src python -c "from cards import part,ground; m=part('box',2); print(ground(m,13.5,-.91))"
```

## 再生成と比較

このフォルダで実行。Linux、Python 3.12、C++17、OpenMP、Embree 4 のヘッダと共有ライブラリ、Node.js を使います。配布しない比較用の4隻もこの手順で作れます。再生成で同名の生成物を置き換えます。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
npm install --no-save --no-package-lock 'gltf-validator'@'2.0.0-dev.3.10'
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
mkdir -p textures
make
python src/surface.py
python src/vessels.py
python src/baseline.py
python src/cards.py
python check.py
node validate.cjs
python src/verify.py
python src/plates.py
PYTHONPATH=src python -c 'from plates import silhouettes; silhouettes()'
```

`work/stills` に1920 × 1080で保存。末尾 a は比較用の旧版、b は新版です。1a・1b は2隻の外板、2 は箱舟の外形、3a〜3c は各階、4a・4b は岸の家と箱、5 は麦袋、6 は壁。7 は嵐の夜、8〜10 は横・正面・遠景、11〜13 は目の高さ1.6 mの甲板と岸、14 は戸と坂板。A〜Cは名前を伏せた比較用です。絞って確認する場合は `python src/plates.py 2 6 --width 960 --aa 2 --folder work/test`。

## 検査結果

|検査|実測値|
|---|---|
|骨の全頂点から内張りまでの左右方向の余裕|商船9,576点で最小30.00 mm、穀物船18,620点で最小15.89 mm。外に出る点は両方0。太い帯は片舷3本|
|箱舟の外壁|釘頭456個。両側の板、柱、戸などの平行な矩形面で投影が重なる組の間隔は最小3.00 mm。1 mm未満0組|
|明かり取り|両舷各101区画、開口450 mm。各区画の中央で下、中、上の3本が壁を通過|
|岸|戸の有効高1.80〜1.99 m。木箱16個の最高部86.72 cm、板幅11.73〜17.66 cm|
|船倉|袋は65.74〜85.58 cm、84個全て異なる高さ。低い腹、寄せた口とひもを別に造形|
|配置|6枚の札を再読込。20地点の2足各6点で1.70 mの直立姿勢を検査、足の誤差0.001 mm未満。6視点の正面最短3.31 m|
|旧版比較|温存した241組の部品・材質で頂点座標と面の添字が一致。変更対象外4隻はファイル全体が一致。船7隻 × 3水面 × 97時点の応答表も同一|
|書き出し|8モデルで glTF Validator のエラー・警告0。対象4モデルは Blender で再読込。最大11.84 MB|

[寸法と視点](dimensions.csv)・[前後の数と外寸](unchanged.csv)・[運動検査](inspection.csv)・[応答](response.csv)・[根拠](資料.md)・[調整](直し方.md)

## まだ弱い所（大きい順）

1. 遠い真横からは箱舟の屋根勾配が読みにくいです。A＝穀物船、B＝箱舟、C＝商船。初見2人の分類は未実施です。
2. 箱舟の貯蔵品の繰り返しが奥で分かります。下層の明るさは見取り用の補助光で、実際の採光量の検証はしていません。
3. 袋は積み替え時に変形しません。坂板の展開は表示用で、接岸先に合わせて動く機構はありません。
