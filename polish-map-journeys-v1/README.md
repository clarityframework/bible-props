# 旅の地図　三景

[見本ZIP](preview/polish-map-journeys-v1.zip) を展開すると、index.html で左右を入れ替えて比較できる。評価前は「全画像と動画」を開かずに3対を見る。stills.html で3段階の画像9枚と無音の動画2本を開ける。外部通信はない。

|キー|上段の地図|下段の情景|動き|
|---|---|---|---|
|sea|出港からローマまでの9地点。赤は航海、青は陸路|岸壁から角帆の船を望む|5秒、各地の名前と光|
|ascent|湖畔からサマリアを経てエルサレムへ。起終点の差約960m|毛織りの服と丘の道|5秒、標高と位置と光|
|exile|行きは赤、帰りは青。同じ回廊を図上で離した|乾いた谷で立ち止まる旅人|静止|

上段は北が上で、距離は折れ点を結んだ概算。点線は推定経路を表す。地図上の宿や史実の日数を再現していない。下段は同じ地域を想定した模式地。1画素ごとに地図と一致する模型ではない。出典と注記は [資料.md](資料.md)。

## 完成場面を描く

Linux x86-64、Python 3.12、[requirements.txt](requirements.txt) のパッケージ、GNU make、C++17、OpenMP、Embree 4 の開発ヘッダと共有ライブラリで動作確認。動画には FFmpeg と libx264 が必要。導入済みの環境でこのフォルダをカレントディレクトリにする。オンラインのデータ、鍵、専用GPUは使わない。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
make
python3 - <<'PY'
from PIL import Image
from stage import make
s = make('sea')
Image.fromarray(s.frame(60)).save('port.png')
PY
python3 still.py 3 32 work
python3 films.py
bash encode.sh
python3 video_check.py
```

- 絵は RGB 1280×720。1プロセスに有効な場面は1つ。次の make を呼ぶ前に使い終える。frame の引数は0〜119。exile は完成した道を固定表示。draw は下段の1280×280だけを返す。動画は24fpsで120枚、各5秒。最後のキーは119/24秒。再生時にループを指定しない。
- 動画を1本ずつ描くなら `python3 films.py sea` のように選ぶ。encode.sh は両方の画像列を使う。再生成は work/、checks/ 内の同名出力を更新する。静止画32標本、動画9標本。静止画の作業履歴を再現するには該当する版のコードと GLB を一緒に使う。
- 外部で開く場合は models/ の自己完結 GLB を使う。上がY、1単位1m。アニメーションは太陽の方向のみ。地図、波の反射、空気遠近は上記の描画関数が付ける。色は線形の頂点色。配置済みのメッシュに位置を二重に加えない。
- placements/ は上がZのm表。各ノードの元ファイル、移動、Z回転（+Xから反時計回り）、倍率、配置後の中心と外寸を記録。カメラは幅36mm換算、下段の中心が光軸。太陽の値は最終コマの光源方向。人物と衣装は立位で固定、指などの目印は形状を持たない。札は完成場面を呼ぶ act で、別の人を置く座席や空き足場は公開しない。

## 再検査

```sh
python3 verify.py
python3 inventory.py
node validate.cjs
python3 pack.py
node gallery_test.cjs
```

検査用に Node.js 22 以降と gltf-validator 2.0.0-dev.3.10、unzip を用意する。pack.py は work/ に上記2本が揃ったあとに使う。[検査結果](検査.md)・[残る課題](弱い所.md)・[直し方](直し方.md)・[使用部品](使った部品.csv)。

|比較|直した所|版|
|---|---|---|
|[原図と第1回](round1/pairs.html)|[文字と向き](round1/ちがう所.md)|7f18ede|
|[第1回と第2回](round2/pairs.html)|[岸と道](round2/ちがう所.md)|9018216|
|[第2回と第3回](round3/pairs.html)|[どこを進むか](round3/ちがう所.md)|ab1df9d|
