# 紙と灯の習作

`assets/` の GLB はそれぞれ単独で開ける。縮尺と原点を変えずに読み込み、同名の JSON のカメラと光を使う。GLB は標準の Y 上、表はメートル、Z 上、正面は +Y。表から GLB へは (x,z,−y) に移す。角度は +X から +Y が正の度、レンズは横幅36 mm換算。配置表の items は同名ノードに適用済みなので二重に移動しない。メッシュを持たない節は姿勢を測る点。空と細かい材質、炎に応じた周囲の明るさの変化は付属の描画器で再現する。

|名前|見える物|照明|
|---|---|---|
|study|机で訳す人、開いたギリシャ語の本、羽根ペン|ろうそくと夜の側窓|
|workshop|木ねじ式の印刷機、版から紙を持ち上げる手|工房の窓|
|door|教会の板戸の掲示、近づいて読む四人|午後の日差し|
|parcel|布の内側の四冊と紐を取る手|作業台への横光|
|cell|格子の下で書く手と小さな机|格子越しの光|
|kitchen|本を開いて読む一人と聞く家族、奥の炉|食卓のろうそく|

`study` と `kitchen` の GLB に炎の5秒の動きがある。人物と紙は静止姿勢。`*.part.json` は呼び出しと撮影位置を選ぶ札。`from scenes import make`、`s = make("study")`、`s.layout()` で配置表を再現できる。`ground(x,y)` は水平な床の高さ。札の時代区分は16世紀の独立した値がないため最も近い medieval を使用した。

## 再生成

Linux x86-64、Python 3.12、NumPy、SciPy、Pillow、C++17、OpenMP、GNU Make と Embree 4 のヘッダ・共有ライブラリを用意する。動画のみ FFmpeg と ffprobe（libx264 対応）が必要。外部通信・登録・認証は不要。このフォルダ内で次を実行する。入出力を上書きするので手元で変更したものは先に別名で保存する。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
make
python build.py build
python verify.py
python roundtrip.py
python build.py draft workshop
python build.py draw
```

共有ライブラリの名前によっては `make EMBREE=-lembree4`。`work/pass3` に静止画が出る。draft は確認用の小さい絵。draw は横1280で、どちらも末尾に構図名を並べて限定できる。保存した比較画像は別添で、ここで生成するのは調整後の版。

## 動画
Bash で以下を実行する。標準出力に出す RGB 画像を順に圧縮し、復号した輝度の列を調べる。

```sh
set -e -o pipefail; mkdir -p work;for name in study kitchen;do
    python build.py film "$name" | ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt rgb24 -video_size 640x360 -framerate 24 -i - -an -pix_fmt yuv420p -c:v libx264 -preset fast -crf 5 -threads 2 -movflags +faststart "work/$name.mp4"
    ffprobe -v error -show_entries stream=nb_frames,duration,width,height,r_frame_rate -of csv=p=0 "work/$name.mp4"
    ffmpeg -nostdin -v error -y -i "work/$name.mp4" -pix_fmt gray -f rawvideo "work/$name.gray"
done
python flicker.py
```

## 検査

- [組立表](assembly.csv) の56部品、264組で横断交差の検出0。意図した交差と離隔の試料で検出器を確認。6枚の札に従って再構成し、立位6点で高さ1.70 mの人型の足裏誤差が1 cm未満。視線の前に近すぎる壁なし。
- [接点表](contact.csv) は無交差の位置から微小に寄せて確認。最初に交差を検出した移動量はペン0.157 mm、紙0.165 mm、荷0.211 mm、腰掛け0.050 mm以内。軸方向に試した上限値。力や指の圧力の測定は行わない。
- GLB を読み戻して頂点誤差0.01 mm未満を確認。glTF Validator は全6点でエラーと警告0、空ノードの情報は関節測定点。別の検査でも6点の浮き・重複面、2動作の飛び・足滑り・手首と指の曲げ過ぎは指摘0。ライブラリを開く3か所は同梱のソースで作る libsun.so。
- [動画](video.csv) は640×360、24 fps、120コマを各1巡。継ぎ目も含め同一コマの連続・単発の飛び・強い点滅と局所的な輝度反転の検出0。動く形は端点を含む各121時刻で交差の検出0。
- [計時](timings.csv) は CPU 4スレッドで配列の準備が最大0.661秒、静止画は描画に最大6.924秒。起動と保存を除く。最大の GLB は3.45 MB未満。

[比較と解釈](比較.md)・[資料と条件](SOURCES.md)・[直し方](直し方.md)・[利用許諾](LICENSE)

## 残る弱点

1. 紙の持ち上げや朗読は手と本の配置で示す。指の握り込みや口の動きはない。初見の第三者による時代、場所、行為の判定は未実施。
2. ギリシャ語の見開きと戸の見出し以外は本文を行の密度で表した。時代の字体や正確な植字、布の中の本の隠し方には解釈が入る。
3. 手と袖の境、耳やひげは近くで角が見える。交差検査は別部品が面を横切る場合が対象で、一部品内部の縫い目や完全な内包を保証しない。
