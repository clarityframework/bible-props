# 石畳と城門の外

4場面の GLB、再生成用のコード、個別の色・法線画像、人物と灯の座標。単位は m。Blender の「ファイル → インポート → glTF 2.0」で一つ開き、`scale-1700mm` を選んでテンキーのピリオドで寄る。地平線が遠いので、全景からのズームには時間がかかる。環境光のあるマテリアル表示で確認する。

|場面|内容|人を置く座標|
|---|---|---|
|[street](assets/street.glb)|長い石畳、左右のわだち、側溝、28軒、門|[40地点](layout/street-places.csv)|
|[lane](assets/lane.glb)|狭い道、28軒、6種の戸口と個別の灯|[40地点](layout/lane-places.csv)|
|[roofs](assets/roofs.glb)|30軒の屋並み、囲い、はしご、干し布、遠方の石台|[5地点](layout/roofs-places.csv)|
|[outside](assets/outside.glb)|土の道、道標、畑、石垣、丘、振り向いたときの門|[12地点](layout/outside-places.csv)|

表は Blender と同じ Z 上向き。X は道を横切り、+Y は門から外へ向く。方角は +Y から時計回りの度数。座標は足裏中央の候補で、人物同士の占有や両足の細かな段差は配置時に確認する。GLB 内の座標は (X, Z, −Y)。`Home-` は建物、`Window-` は灯皿、`Wick-` が独立した炎。組み込みの色と法線は [maps](maps/) にもある。

## 同じ場所で城門を取り替える

街路は独立した4景。大通りと門外の原点は、[基準の城門](https://github.com/clarityframework/bible-props/tree/bda2b02f3819c02a1654e8357d9ecf969e437402)と共通。基準の `Jerusalem.glb` を回転・拡縮せず同じ原点に置く。基準から使うのは `Wall`、`Gate_Frame`、`Door_L`、`Door_R`。この場面の `Gate-substitute` を隠す。`street` と `outside` を併用するときは、大通り側の `Approach-placeholder`、門外側の `village` と `Home-`、重複する丘と物差し人形も隠す。広い城壁の両端は遠景用で、元の門だけを使う場合は左右の延長壁が別途必要になる。

## 再生成

このフォルダで実行する。検証環境は Linux、Python 3.12.14、NumPy 2.3.5、SciPy 1.17.0、Pillow 13。形状だけの出力は最初の3個で動く。既存の出力ディレクトリには重ね書きしない。

```sh
python build.py street
python build.py lane --seed 70 --width 2.6
python audit.py
```

結果は `output` の場面別フォルダ。既定の乱数種は37。幅は大通り4～8、小道2～3。`audit.py` は標準の4景を再生成し、寸法、石の配列、縮尺、20 mの通路、光源方向、カメラ、座標表、GLBと画像のバイト一致を調べる。数値・圧縮ライブラリは版をそろえる。

静止画には C++17、OpenMP、Embree 4 の開発用ヘッダと共有ライブラリ、make が必要。`make` でローカルの描画ライブラリを作る。CPUでカメラ光線と影を追う。

```sh
make
OMP_NUM_THREADS=4 python build.py street --shot walk --time noon
python build.py lane --shot lamp --time evening --lit 74
python build.py roofs --shot overlook --time morning --pixels 1280
python build.py outside --shot return --time moon
```

各景の既定視点は `walk`。実行時に他の視点も表示する。時刻は朝8時 `morning`、`noon`、夕方6時 `evening`、満月 `moon`。光源方向を場面全体で共有する。昼は消灯、夕方は約71%、夜は約91%を点灯。`--lit` を0から1ずつ増やすと、[大通り80灯](layout/street-windows.csv)、[小道74灯](layout/lane-windows.csv)、[屋並み54灯](layout/roofs-windows.csv)の順序表に沿って変わる。GLBで消灯するときは該当する `Wick-` を非表示にする。時間別の空、点光源とカメラは描画側にある。

## 大通りを歩く

```sh
OMP_NUM_THREADS=4 python build.py street --frames --time noon
ffmpeg -framerate 24 -start_number 0 -i output/frames/%03d.png -frames:v 96 -an -c:v libx264 -pix_fmt yuv420p -crf 21 -movflags +faststart walk.mp4
```

毎コマ3Dの視点を移す。4秒で5.2 m、目の高さは約1.62 m。20 m区間の通行確認は動画とは別に行った。

[資料](SOURCES.md)　[検査表](checks.csv)　[幅と乱数を変えた例](variants.csv)　[形状生成の秒数](layout/times.csv)　[各画像の秒数](layout/render.csv)　[修正手順](直し方.md)

## まだ弱い所

1. 遠くの屋根や門外の樹冠には単純な面が残る。遠景の丘と石台も略形。街の印象は資料と比較して自己確認し、初めて見る人への識別試験は未実施。
2. 連続する家の形と石の並びには差をつけたが、戸口の道具は6種類を変形して繰り返す。戸と小窓は外観用で、家の奥へは入れない。
3. 街路と門外の門は位置合わせ用の簡略版。基準モデルの石の欠けや扉の金具まで寄る場合は上記の交換手順を使う。

## 測定記録

- 4景で個別の灯208個、配置候補97か所。大通りの実際の壁間5.796～6.531 m、小道2.552～2.749 m。28軒ずつの寸法組と石材の相対頂点列を比較し、それぞれ28通り。通路の中央幅0.44 mについて高さ0.11～1.87 mを検査し、前後の景色を0、10、20 mで比較した。実寸を変えた5通りも通過。
- `doorway.py` は既存の部品検査向けの石の縦枠と木の上枠。9部品、既定値と3例で70,114、68,644、71,836、80,178三角形。部品検査をすべて通過。風景本体は `audit.py` で調べ、4点とも Khronos glTF Validator のエラーと警告0件。Blender 4.3.2 に計569オブジェクトを読み込んだ。
- CPU 4スレッド環境で生成0.30～2.44秒、書き出し0.33～0.97秒。静止画21枚は1920×1080、個別の実描画時間は `layout/render.csv` に記載。小道の灯の接写は全点灯。動画向け1280×720の連番96枚は生成・保存に211.21秒。動画は24コマ毎秒、無音、4.000秒。隣接視点の最大移動は約5.96 cm。全コマを復号し、縮小した輝度面に重複や急な全画面の明滅がないことを確かめた。処理時間は同時実行の負荷を含む。
