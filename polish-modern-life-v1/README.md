# 日常の六景

6組の室内と車両に、服を着た人、家具、手元の小物、視点、光を合わせた。座標はメートル。完成した形は models/ 内のGLBだけでも開ける。ZIPとこのフォルダを使うのに通信、鍵、課金は不要。

## まず画像を見る

[比較用ZIP](preview/polish-modern-life-v1.zip) を展開する。初見の比較には index.html を開き、A・Bの画像を押して2倍に拡大する。メモ欄に時代、場所、動作と選んだ理由を書く。6組が終わると版と選択数を表示する。保存や送信はしない。説明と一緒に見たい場合は最初から stills.html を開く。各行が左から第1、第2、第3稿。画像を押すと原寸、再生ボタンで動画。

|キー|視点と動作|GLBの三角形数|立位・座位|開く秒数|
|---|---|---:|---:|---:|
|ward|夜の病室、付き添いの手、毛布と呼吸|121,462|2・0|0.779|
|tea|台所、開いた詩編とお茶|168,852|2・0|0.622|
|wake|葬儀後、残る椅子の列と供花|153,738|2・10|0.442|
|rail|朝の停車中の電車、背後から見る窓際の人|122,498|2・2|0.262|
|chapel|教会、年配の人が本を重ねる手元|126,078|2・12|0.331|
|sedan|夜の駐車場、雨滴のついた車窓の奥で手を合わせる人|256,014|2・0|0.339|

## 手元の場面を使う

- 例として models/ward.glb と placements/ward.json を組で読み込む。GLBは通常のY上向き。表のZ上向き座標をGLBに直すと (x,z,−y)。カメラと照明は表の値で別途配置する。プレビューのガラス、陰影、色調は付属の描画器に合わせている。
- 表の objects はメッシュ名単位。頂点に位置と回転を適用済みなので、原点・回転・倍率は単位変換のまま。centre_m は境界箱の中心、size_m は軸に沿う寸法。再度中心へ平行移動しない。個々の椅子のように複数の形がひとつの名前に属す場合がある。
- eye は目の位置、look は注視点、lens は横36 mmに対する焦点距離mm。lamps は順に x,y,z、相対出力、RGB、半径、間接光係数。environment は太陽方向、主光、環境光と露出。stand は x,y,方位角、seat は x,y,座面のz,方位角。札の方位角は度、0で−Y、180で＋Y。person は生成時の人物原点と回転角で、こちらは素体が＋Y向き。
- ward と rail のGLBで Breath を再生すると呼吸と小さな姿勢変化が見える。24 Hz、5秒。時刻0を含み終端を含まない120コマを動画にした。GLBには時刻5秒の補間用キーもある。肌や服は節ごとに形を作り、動く面には並進トラックを入れた。空のノードは関節位置の目印。
- weekday-*.part.json はプログラム用の札。stage.make は一度に1場面を保持する。ground は直前に開いた場面の床だけを測る。床の指定点以外で段差や家具の上面を探す機能はない。

## オフラインで再現する

Linux、Python 3.12、requirements.txt の3パッケージ、Make、C++17とOpenMP、Embree 4の開発用ファイルが必要。検査に Node.js と gltf-validator 2.0.0-dev.3.10、OpenCV 5.1、UnZip、動画に libx264 付き FFmpeg を使用。インストール済みの環境で、この README の隣から順に実行する。完全な再生成には書き込み可能なコピーを使う。検査は Python の最適化オプションを外して実行する。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
make
python3 -c "import stage; p=stage.make('ward'); print(p['eye'], p['ground'](*p['stand'][0][:2]))"
python3 check.py
node validate.cjs
```

完成版の6組を作り直す場合は次の順序を使う。最初の2回の観察画像は当時の構図と形を保存した記録。history.py は現在の ZIP からそれを復元する。別の ZIP からなら第1引数にパスを渡す。異なる既存画像には上書きしない。

```sh
python3 history.py
python3 src/materials.py
python3 src/leaf.py
python3 cycle.py 3
python3 stage.py
python3 check.py
node validate.cjs
python3 films.py
sh encode.sh
python3 video_check.py
python3 pack.py
node gallery_test.cjs
```

途中確認なら python3 cycle.py 3 chapel のようにキーを絞れる。work/v3 に静止画、work/film に動画の連番、work にMP4ができる。座標表・札は stage.py で再計算する。別の場所にヘッダーを置くときは make CPPFLAGS=-I/path/to/include、ライブラリ名は make EMBREE=-lembree4 などで指定できる。

## 検査の読み方

|結果表|対象と検出結果|
|---|---|
|[inspection.csv](checks/inspection.csv)|別途、6組のGLBの支持、共面、人物・硬い物の重なりを検査した。最終各組で3項目すべて検出0。時代の確認は6枚の完成画像と物の一覧を目視して不整合0。初見の人による識別は未実施。|
|[sets.csv](checks/sets.csv) / [validation.csv](checks/validation.csv)|全6ファイルで形式エラー・警告0。最大12,973,224バイト。開く時間はCPUで画像展開とレイ検査の準備まで。ファイル生成、コンパイル、画像描画を含めていない。|
|[contact.csv](checks/contact.csv) / [camera.csv](checks/camera.csv)|札から関数を呼び、1.70 mの関節人形を12点で立たせ、24席に座らせた。両靴底計30点の最大床差5.37 mm。床差10 mm以上、座面差6 mm以上、視線が手前の壁で止まる場合は失敗。6視点で失敗0。|
|[breath.csv](checks/breath.csv)|2本とも足の移動0、急な戻り0。手首6.6度、指の曲がり14度。全240コマをGLBの位置に展開して硬い物との深い侵入を検査。肌15 mm、服35 mmで各0。|
|[video.csv](checks/video.csv)|864×486、各24 fps×5秒。連番とMP4を読み戻して8ビット輝度を比較。25階調超の明暗反転が面積5%を超える点滅0、前後2コマの平均からの平均絶対差が2階調を超える飛び0。|

check.py、validate.cjs、video_check.py は今回の形と画像を直接測る。inspection.csv と breath.csv は別検査と目視時の記録なので、形を変えたら別途測り直す。全体の動作と小さな接触の見落としを区別するため、検出の範囲を[弱い所](弱い所.md)に記した。

[観察の記録](比較記録.md) ・ [直し方](直し方.md) ・ [資料と利用条件](資料.md) ・ [新作部分の許諾](LICENSE)
