# 遠くの光　六景

雲、波、火、鏡面、谷、光る城壁と、それらを見ている人をコードで描いた。人物の身長は1.70 m。視点、注視点、レンズを各組で固定したまま三度描き、静止画に加えて扉と火の輪を動かした。

## 見る

[プレビュー](preview/polish-visions-v1.zip) を展開する。初見なら index.html で時代・場所・動作と理由を記し、気に入った方を選ぶ。順番と左右は毎回変わる。各画像はクリックで2倍になる。結果は6組の回答が終わってから表示し、外へ送らない。比較と動画を先に見るなら stills.html を開く。左から第1、第2、第3稿、各1280×720。動画は無音、864×486、24 fps、各5秒。

|キー|見えるもの|三角形数|開く秒数|浮き・深い侵入・共面・時代の不一致|
|---|---|---:|---:|---|
|doors|階段の向こうで開く門|64,000|0.038|0・0・0・0|
|deep|荒れた海に現れる影|448,688|0.253|0・0・0・0|
|wheels|火と輪の縁の目|221,764|0.083|0・0・0・0|
|glass|ガラスの海に映る空の御座と七灯|57,520|0.025|0・0・0・0|
|valley|散らばる骨と谷の静けさ|477,920|0.147|0・0・0・0|
|city|遠い光に浮かぶ都|179,248|0.064|0・0・0・0|

## 部品を開く

models/ 内の各GLBは単独で開ける。動き付き2組では Reveal の再生を選ぶ。一般のGLBビューアでは背景や光、鏡の反射が異なる。制作時の見え方は専用描画器とプレビューで確認できる。

- placements/ の同名JSONは1単位1 m、上がZ。GLBは標準のY上。表の (x,y,z) からGLBへは (x,z,−y) に変換する。
- objects の name はGLBのノード名。origin_m と yaw_deg は原点とZまわりの角度。scale は倍率。center_m と size_m は初期姿勢での境界箱の中心と寸法。部品名は材質ごとのまとまりで、同じ壁の石をまとめる場合がある。
- eye、look、lens は目、注視点、横36 mm換算焦点距離。sun は光源への単位方向、lamps は x,y,z、RGB、相対強度。gain は露出。person は人物の原点と向き。stand は追加の人を置ける x,y,角度。角度は度、0で＋Yを向く。御座を座席として登録していない。
- vision-*.part.json に関数と初期値を収録。stage.make が読み込んだ最後の場面を保持する。ground(x,y) は登録した立ち位置の周囲の足場を返す。同時に別場面を開く場合はプロセスを分ける。

## 作り直す

Linux x86-64、Python 3.12、requirements.txt の NumPy と Pillow、C++17、OpenMP、Make、Embree 4 のヘッダと共有ライブラリを用いる。検査には Node.js と gltf-validator 2.0.0-dev.3.10、OpenCV 5.1、Info-ZIP unzip、動画には libx264 付き FFmpeg を使った。導入済みなら網や鍵は不要。以下はこの README がある場所で実行する。Python の最適化は無効にしておく。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
make
python3 -c "import stage; w=stage.make('glass'); w.draw(960).save('glass.png')"
python3 check.py
node validate.cjs
```

ヘッダやライブラリの場所が異なれば make の CPPFLAGS と EMBREE を指定する。次は完成版の全体を作り直す例。同名の生成物は置き換わるので別コピーを使う。作業領域は約400MB。

```sh
python3 history.py
python3 build.py 3
python3 still.py 3
python3 cards.py
python3 check.py
node validate.cjs
python3 films.py
sh encode.sh
python3 video_check.py
python3 pack.py
node gallery_test.cjs
```

第1、第2稿は当時の生成結果であり、history.py で同梱ZIPから work/v1、work/v2 に取り出す。history.py の第1引数に保管した ZIP を指定することもできる。完成版の生成器で 1、2 を指定した場合は一部の改良を切った試写になる。過去の全変更を巻き戻す機能はない。

## 検査範囲

- [形と時間](checks/sets.csv) はGLBをCPUで読み、配列と交差判定の準備を終えるまで。最大11,658,744バイト。[GLB](checks/validation.csv) はエラーと警告が全6組で各0。情報表示は関節を示す47点。
- [接地](checks/contact.csv) は札から呼んだ各地点に実際の身長1.70 mの着衣人形を移し、靴の下の面を126点ずつ測った。最大0.001 mm未満。1 cm以上ずれると失敗する。[視線](checks/camera.csv) は6本とも手前の壁に遮られていない。門の中心は空へ抜けるので2000 mは測定限界。
- [観察と形の履歴](checks/inspection.csv) は別途の検査記録。浮き、共面、硬い閉じた形への深い侵入（肌15 mm、衣服35 mm）、分類違いと判定不能数を区別した。時代は現代の服、小物や機器の混入を目視確認。第三者の選択や場面の識別は未採点。
- [動き](checks/motion.csv) は最終キーを含む121点。足の移動、急な戻り0。手首5.8度、指の曲がり7度。python3 stage.py work/poses で各0、20、40、60、80、100、119コマを固定したGLBにできる。14時点で人の深い侵入0。
- [映像](checks/video.csv) は連番と復号後の全240コマを比較。8ビット輝度で25超の上昇・下降反転が面積5%を超える点滅、前後平均との差の絶対値の平均が2を超える飛びは各0。
- [画像の照合](checks/comparison.csv) で各回のカメラと画像の SHA-256 が分かる。別途の検査と目視の表は当時の記録。形を変えたら再測定する。

[3回の観察記録](比較記録.md) ・ [資料と利用範囲](資料.md) ・ [残る課題](弱い所.md) ・ [直し方](直し方.md)
