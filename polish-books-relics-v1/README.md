# 書記の机を接写する

[見本をまとめたZIP](preview/polish-books-relics-v1.zip) を展開して index.html を開く。通信・音声なし。最初は3組の順番と左右を混ぜる。絵を押せば2倍で見られる。見終わるまで A と B が何回目かは表示しない。時代、場所、何をしているところかは、選ぶ前に別紙に残す。投票結果は保存も送信もしない。

|キー|最終画像|用途|
|---|---|---|
|book|[冊子](round3/book.jpg)|羊皮紙の見開きの1枚を返す途中。1画面の静止姿勢。|
|tablet|[蝋板](round3/tablet.jpg)|木枠に沿って光を動かすと、尖筆で刻んだラテン語の3行が浮き出る。|
|seal|[印と銀貨](round3/seal.jpg)|印の石と封蝋の左右が逆の花、無銘の銀貨の起伏を横光で見比べる。|

すぐ使う場合は models の各GLBを開く。メートル、glTFはY上。layouts の同名JSONはZ上。変換はglTFの (x,y,z) を (x,−z,y) に写す。メッシュには移動と回転を適用済み。JSONの値を重ねて適用しない。tablet と seal のGLBには KHR_lights_punctual の灯の移動が入っている。0〜5秒、121鍵。見本は24 fpsで最後の境界を除く120コマ。定常光、天板からの照り返し、露出と金属の反射は見本の描画器で計算する。他の表示器では明るさが変わる。

## 読み込みと描画

Linux、Python 3.12、C++17、OpenMP、Embree 4 のヘッダーと共有ライブラリを用意する。Pythonの版は requirements.txt に記した。再生に必要なパッケージはNumPy、SciPy、Pillow。書き出し直す場合だけOpenCVとmeshoptimizerも使う。手元の導入済み環境からこのディレクトリで実行する。外部接続や鍵は使わない。

```sh
make
python test_parts.py
python src/contacts.py models/*.glb
python src/render.py --samples 6 --ao 8 --out out/check book tablet seal
python src/poses.py out/fixed
python src/film.py tablet .
python src/film.py seal .
bash movies.sh
python pack.py
```

一般の開発用リンク名がある場合は `make EMBREE=-lembree4`。動画にはFFmpegとlibx264を使う。作業用に2 GB程度必要。各場面を単独で試すなら `bash movies.sh seal`。FFmpegに送る前と復号後の全コマを検査し、out に数値と生画像を置く。別途、Node.jsからgltf-validatorが見える環境なら `node validate.cjs`。parts.py の load はプロセスごとに最後に開いた一場面を保持する。

## 元の部品から組み直す

元のファイルが必要なのはこの工程だけ。[部品一覧](使った部品.csv) の各版を読み取り用に置き、次の環境変数を絶対パスで設定する。各変数は README.md が入る**部品のディレクトリ**を指す。writing-v1 だけはリポジトリ直下。

|変数|対象|
|---|---|
|SCRIBE|writing-v1|
|RELIC|relics-close-v1|
|HAND|hands-on-things-v2|
|WEAVE|textile-close-v1|
|TYPE|word-surfaces-v1|
|SILVER|materials-household-v3|

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
mkdir -p out
here="$PWD"
(cd "$SCRIBE" && python writing.py codex --text samples/codex.txt --page 0 --turn 0.31 "$here/out/turned.glb")
cp -R "$WEAVE" out/weave-input
(cd out/weave-input && python cloth_look.py --sample flax --maps-only --out "$here/out/flax.blend")
python src/build.py --version 3
python cards.py
python src/verify_pose.py
python test_parts.py
python src/contacts.py models/*.glb
```

新しい作業用コピーで1回実行する。亜麻の生成器は自身の work に共有ライブラリを書くのでコピー側を使用。掲載画像は3回目の本と板が samples 4、ao 6、印が samples 8、ao 8。1回目は本と板が 6 と 7、印が 7 と 7。2回目はすべて 5 と 6。別の版を試す場合は `python src/build.py --version 2 --root out/second` と `python src/render.py --root out/second --out out/second-views --samples 5 --ao 6` のように出力を分ける。

[1回目](round1/違い.md)・[2回目](round2/違い.md)・[3回目](round3/違い.md)・[調整の仕方](直し方.md)・[資料と許諾](資料.md)・[検査の記録](検査.md)
