# 同じ場所の、昔と今

七つの場所を、同じカメラ、同じ石の位置から二通りの姿で見るための立体と画像。外部の画像や接続は不要。

**最初に見るなら [比較用のZIP](preview/then-and-now-v1.zip) を展開し、`index.html` を開く。** 「7か所を見る」で場所を選び、下のつまみを動かす。左に古代、右に現代が見える。「復元の根拠」で色分けと標高の図に切り替わる。場所をまだ知らない人に試す場合は、先に「3秒の観察」を選ぶ。

|場所|古代|現代|根拠図|移り変わり|
|---|---|---|---|---|
|01 南の段|[三つの開口](preview/south-then.jpg)|[塞がれた門](preview/south-now.jpg)|[図](preview/south-evidence.jpg)|[7秒](preview/south.mp4)|
|02 ゲッセマネ|[園の想定](preview/olive-then.jpg)|[囲いのある園](preview/olive-now.jpg)|[図](preview/olive-evidence.jpg)|コードで生成可|
|03 ガリラヤ湖|[漁村の岸](preview/shore-then.jpg)|[桟橋](preview/shore-now.jpg)|[図](preview/shore-evidence.jpg)|コードで生成可|
|04 シロアムの池|[水辺の段](preview/pool-then.jpg)|[発掘中の段](preview/pool-now.jpg)|[図](preview/pool-evidence.jpg)|[7秒](preview/pool.mp4)|
|05 ローマ|[楕円の外周](preview/rome-then.jpg)|[現れた内壁](preview/rome-now.jpg)|[図](preview/rome-evidence.jpg)|コードで生成可|
|06 リヨン|[拡張後の客席](preview/lyon-then.jpg)|[芝生の遺構](preview/lyon-now.jpg)|[図](preview/lyon-evidence.jpg)|[7秒](preview/lyon.mp4)|
|07 エフェソ|[大劇場](preview/ephesus-then.jpg)|[残る客席](preview/ephesus-now.jpg)|[図](preview/ephesus-evidence.jpg)|コードで生成可|

「現代」は写真で確認した発掘や整備の一時期。とくに池は現在も変わっている。根拠図の青緑は資料に手掛かりのある形、黄土色は推定。ゲッセマネは古代の園の場所と木を特定できないため、園全体を黄土色にした。下の折れ線は現在の標高から作った比較用の起伏。左端から右端へ、奥向きの方位を中心に左80°から右80°までの9方向を示す。

## 立体を使う

[models](models) に各場所の `-then.glb` と `-now.glb` がある。単位はm。glTFの上は+Y。ビューアで `Locked_view` を選び、16対9、画角自動調整なしで見る。遠景も入っているため、全体を画面に収める設定では建物が小さくなる。二つのファイルを重ねる場合は片方だけを表示する。光、空、粒状の表面、反射、砂ぼこりはCPU描画時に付く。

札は各GLBと同名の `.part.json`。札と生成コードは +Z が上で、GLBの座標は (x,z,−y)。`size_m` は遠景と水面まで含む。立ち位置は歩行経路の保証をしない。指定位置で形を読みたい場合は NumPy があれば次が動く。

```python
import json
from pathlib import Path
from scene import load, ground

card = json.loads(Path("south-now.part.json").read_text(encoding="utf-8"))
part = load(card["name"])
x, y, yaw = card["stand"][0]
print(part["path"], (x, y, ground(part, x, y)), yaw)
```

## 再作成と検査

Linux の CPU で作成。Python 3.12、NumPy 2.3.5、Pillow 13、C++17、OpenMP、Embree 4 のヘッダーと共有ライブラリ、Make、Noto Sans CJK JP、FFmpeg 7.1（libx264あり）と ffprobe を使用。GLBの規格検査に Node.js 24 と gltf-validator 2.0.0-dev.3.10 を別途使う。いずれも導入済みの端末で実行する。通信も鍵も不要。実験用のコピーで、次の順にこのフォルダから実行する。動画の作業用データを含め空き2 GBが目安。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE
mkdir -p work checks models preview
make
python3 src/export.py
node validate.cjs
python3 test_scene.py
python3 src/plates.py
python3 src/pairs.py
python3 src/film.py 146
python3 src/pack.py
```

- ヘッダーの場所が異なる場合は `make CPPFLAGS="-I/opt/embree/include" EMBREE="-L/opt/embree/lib -lembree4"` のように指定する。書体の場所は `FONT_JP` に指定できる。
- 例えば `python3 src/match.py work/sample 768 3 2 4` は池の2枚だけを幅768、3標本、周囲の遮蔽2光線で試す。生成、検査、静止画、動画の各コマンドの最後に番号を並べると対象を絞れる。動画の数値検査は書き出すたびに行う。配布動画は01、04、06だけで、ほかの4か所は中間形と位置を検査した。
- [資料と利用条件](資料.md) ／ [検査と限界](検査.md) ／ [直し方](直し方.md) ／ [ライセンス](LICENSE)
