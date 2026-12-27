# 布の囲いから釉薬の門まで

`assets/` の GLB はそれぞれ単独で開ける。縮尺と原点を変えずに読み込み、同名の JSON のカメラと光を使う。GLB は標準の Y 上、表はメートル、Z 上、正面は +Y。表から GLB へは (x,z,−y) に移す。角度は +X から +Y が正の度、レンズは横幅36 mm換算。配置表の items は同名ノードに適用済みなので二重に移動しない。メッシュを持たない節は姿勢を測る点。空と細かい材質、炎に応じた周囲の明るさの変化は付属の描画器で再現する。

|構図|光と配置|動く物|
|---|---|---|
|camp|荒れ野の夜明け、天幕と布の囲い|静止|
|bread|南の七灯、北のパン、奥に香の器|炎|
|veil|織りの幕と亜麻をまとった背中|画面左外の炎とその照り返し|
|hall|金の壁と左右五基の燭台|静止|
|columns|高窓、二人の背中と奥の高座|静止|
|gate|青釉の門、両脇の縁石と列|静止|

`*.part.json` が部品ごとの札。`from scenes import make`、`s = make("bread")`、`s.layout()` で照明と配置表を取り出す。`ground(x,y)` は平らな床の高さ。高座や遠景の稜線は歩行範囲外。

## 再生成

Linux x86-64、Python 3.12、NumPy、SciPy、Pillow、C++17、OpenMP、GNU Make と Embree 4 のヘッダ・共有ライブラリを用意する。動画のみ FFmpeg と ffprobe（libx264 対応）が必要。外部通信・登録・認証は不要。このフォルダ内で次を実行する。入出力を上書きするので手元で変更したものは先に別名で保存する。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
make
python build.py build
python verify.py
python roundtrip.py
python build.py draft veil
python build.py draw
```

共有ライブラリの名前によっては `make EMBREE=-lembree4`。`work/pass3` に静止画が出る。draft は確認用の小さい絵。draw は横1280で、どちらも末尾に構図名を並べて限定できる。保存した比較画像は別添で、ここで生成するのは調整後の版。

## 動画
Bash で以下を実行する。標準出力に出す RGB 画像を順に圧縮し、復号した輝度の列を調べる。

```sh
set -e -o pipefail; mkdir -p work;for name in bread veil;do
    rate=15
    if [ "$name" = veil ]; then rate=1; fi
    python build.py film "$name" | ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt rgb24 -video_size 640x360 -framerate 24 -i - -an -pix_fmt yuv420p -c:v libx264 -preset fast -crf "$rate" -threads 2 -movflags +faststart "work/$name.mp4"
    ffprobe -v error -show_entries stream=nb_frames,duration,width,height,r_frame_rate -of csv=p=0 "work/$name.mp4"
    ffmpeg -nostdin -v error -y -i "work/$name.mp4" -pix_fmt gray -f rawvideo "work/$name.gray"
done
python flicker.py
```

## 結果

[比較](比較.md) と [出典](SOURCES.md)、[直し方](直し方.md)、[利用条件](LICENSE) を参照。

- [組み立て](assembly.csv) は134部品、2016組で交差の検出0件。意図的に重ねた試料でも確認。札から再構成し、各立ち位置に1.70 mの人型を置いた6点で足裏の誤差は1 cm未満。視線の手前に壁なし。門だけは中央の線が奥へ抜ける。GLB を読み戻し、頂点の差が0.01 mm未満であることと、各動作の両端を含め121時刻で別部品との交差がないことを確かめた。
- 別の検査でも6点の浮き・重複面、動き2点の足滑り・飛び・過屈曲の指摘はすべて0。人物は固定で手首7.4度、指の曲げ18度。外部ライブラリの読み込み3か所は付属コードで作る libsun.so。glTF Validator は6点ともエラー・警告0。空ノードの通知は姿勢測定点。
- [計時](timings.csv) は CPU 4スレッドで形の準備が最大1.573秒、描画は最大11.965秒。起動と画像保存は含まない。最大ファイルは約9.29 MB。動画は24 fps、640×360、各5秒で[検査値](video.csv)は復号後120コマを循環させて計算した。初期の圧縮で veil に同一コマが生じたため圧縮を弱めた。最終版で連続同一コマ、単発の飛び、24×24画素の強い点滅と8×8画素の瞬間的な明滅の検出は各0。

## 弱い所

1. 人物の肩や歩幅、遠い王の表情は単純で、列の疲れは主に背の傾きに頼る。初見の第三者が場所や行為を読み取れるかは未検証。
2. 柱の彩色、行列路と門の混在、翼の模様や儀礼具の形に推測がある。細かい織りの斜線と金の反射には拡大すると段差や粒が残る。
3. 交差の検査は別の部品の三角形が面を横切る場合が対象。同一部品の継ぎ目、完全な内包や小さな輝度変化は別途目で確認する。
