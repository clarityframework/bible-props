# 朝の光と灯

`assets/` の6つの GLB は独立している。それぞれ1ファイルずつ、縮尺と原点を変えずに開く。直後に使うなら下の表から名前を選び、同名の JSON のカメラと光を使う。ファイルは glTF 2.0 標準の Y 上、表はメートル、Z 上、正面は +Y。表から glTF への変換は (x,z,−y)。角度は +X から +Y が正の度。レンズは横幅36 mm換算。

|名前|見える物|光源|
|---|---|---|
|path|三つの香料壺と後ろ姿|夜明け前の空|
|opening|岩の開口から見える木と草|低い朝日|
|fold|台上の大きな布と別に置いた小布|斜光|
|room|閉じた木戸、腰掛けの三人と低い卓|窓側の弱い光と油灯|
|lake|岸の炭、魚とパン。奥に二人|日の出と炭火|
|guard|封をした円盤、槍と見張り|夜空とたき火|

`room` と `guard` の GLB に5秒の炎の動きがある。点光源の変化、空、素材の細かい凹凸は付属の描画器で再現する。配置表の items は GLB 内の同名ノードに適用済みで、読み込み後に二重に移動しないこと。メッシュを持たない節は姿勢を測るための点。`*.part.json` は関数と立ち位置を選ぶ札。`from scenes import make`、`s = make('room')`、`s.layout()` で表を再現できる。`ground` は立ち位置を含む平らな床・土の高さ。山と水には適用しない。腰掛けは人物で埋まっている。

## 再生成

Linux x86-64、Python 3.12、NumPy、SciPy、Pillow、C++17、OpenMP、GNU Make と Embree 4 のヘッダ・共有ライブラリを用意する。動画のみ FFmpeg と ffprobe（libx264 対応）が必要。外部通信・登録・認証は不要。このフォルダ内で次を実行する。入出力を上書きするので手元で変更したものは先に別名で保存する。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
make
python build.py build
python verify.py
python roundtrip.py
python build.py draft opening
python build.py draw
```

共有ライブラリの名前によっては `make EMBREE=-lembree4`。`work/pass3` に静止画が出る。draft は確認用の小さい絵。draw は横1280で、どちらも末尾に構図名を並べて限定できる。保存した比較画像は別添で、ここで生成するのは調整後の版。

## 動画

Bash で以下を実行する。標準出力に出す RGB 画像を順に圧縮し、復号した輝度の列を調べる。

```sh
set -e -o pipefail; mkdir -p work;for name in room guard;do
    python build.py film "$name" | ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt rgb24 -video_size 640x360 -framerate 24 -i - -an -pix_fmt yuv420p -c:v libx264 -preset fast -crf 15 -threads 2 -movflags +faststart "work/$name.mp4"
    ffprobe -v error -show_entries stream=nb_frames,duration,width,height,r_frame_rate -of csv=p=0 "work/$name.mp4"
    ffmpeg -nostdin -v error -y -i "work/$name.mp4" -pix_fmt gray -f rawvideo "work/$name.gray"
done
python flicker.py
```

## 結果と限界

[変化の記録](比較.md) と [出典・条件](SOURCES.md)、[直し方](直し方.md)、[利用許諾](LICENSE) を参照。

- [組立検査](assembly.csv) は84部品の661組。交差検出0。接触させた試料と離した試料も検査。札の関数から床と立位6点を取り出し、1.70 m の人型で足裏差1 cm未満、6視線の正面に近い壁なし。書き出し後も座標のずれが0.01 mm 未満であること、炎を含め両端を含む121点ずつで交差がないことを検査した。
- 別系統の検査では6形状の浮き・重複面の指摘0。2つの動きで足滑り・飛び・手首と指の曲げ過ぎの指摘0（手首7.4度、指18度）。人物は固定姿勢。ライブラリを開く3か所はいずれも同梱のソースから組み立てる libsun.so。glTF Validator は6点ともエラー・警告0。空ノードの情報は姿勢の測定点。
- [映像](video.csv) は640×360、24 fps、120コマずつ。終端をまたぐ比較も含め1コマの飛び・24角の輝度反転52超・8角の輝度反転36以上の検出0。[計時](timings.csv) は CPU 4スレッド、組立から描画用配列まで最大2.674秒、1枚の描画は最大3.592秒。別ソフトの起動と画像保存は含めない。

### 残る弱点（影響の大きい順）

1. 肩や背中の外形がまだ硬い。初見の第三者が年代、場所、行為を読み取れるかは未検証。
2. 魚のひれ、焼き目と遠景の樹冠は簡略形。衣装や装備の細部、岩室の位置関係に推定を含む。
3. 交差は別部品間の三角形が互いの面を横切るかを調べる。一つの部品にまとめた縫い目や接合部、完全な内包、画素単位の微小な明滅までは保証しない。
