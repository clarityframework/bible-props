# 石の家で働く手

1世紀の東地中海の暮らしを想定した3場面。`assets` の GLB に体、長衣、室内、小物、埋め込み模様、姿勢の目印を収録。人物は動作の途中で静止。glTF は右手系・Y上、配置表は m・Z上、変換は (x,y,z) → (x,z,−y)。表の yaw_deg は上軸回りの度数。

| 場面 | 置き場所と光 | 1回目 | 2回目 | 3回目 | 動く箇所 |
|---|---|---|---|---|---|
| パン生地 | [knead](knead.json) | [絵](round1/knead.jpg) | [絵](round2/knead.jpg) | [絵](round3/knead.jpg) | 油灯の火と照り返し |
| 水差し | [pour](pour.json) | [絵](round1/pour.jpg) | [絵](round2/pour.jpg) | [絵](round3/pour.jpg) | 水、火と照り返し |
| 網を繕う手と待つ子 | [stitch](stitch.json) | [絵](round1/stitch.jpg) | [絵](round2/stitch.jpg) | [絵](round3/stitch.jpg) | 静止 |

## 開いて描く

そのまま見る場合は GLB 対応のビューアで開く。光と露出を合わせて描くにはこのフォルダで次を実行。Linux、C++17、OpenMP、Make、Embree 4 のヘッダーと共有ライブラリ、Python 3.12、NumPy、Pillow を使用。通信不要。既定のリンク名が合わない時は `make EMBREE=-lembree4`。

```bash
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
make -j2
python verify.py
python build.py draft
python build.py draw
python freeze.py
```

`work/draft` は640幅、`work/pass3` は1280×720。1枚だけなら `python build.py draw pour`。カメラは36 mm幅の画面に対する焦点距離。`python freeze.py` で5時点ずつの形を `work/baked` に書き出せる。明るさの変化は描画時に計算する。GLB 自体には各5秒、24 fps、終点を含む121時点の形の変化がある。

## 5秒の動画を作る

FFmpeg、ffprobe、libx264 と Bash を使う。生成後、連結の境目も含め全コマの明暗の差と局所点滅を測る。

```bash
set -e -o pipefail; mkdir -p work;for name in knead pour;do
    python build.py film "$name" | ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt rgb24 -video_size 640x360 -framerate 24 -i - -an -pix_fmt yuv420p -c:v libx264 -preset fast -crf 1 -bf 0 -x264-params no-fast-pskip=1 -threads 2 -movflags +faststart "work/$name.mp4"
    ffprobe -v error -show_entries stream=nb_frames,duration,width,height,r_frame_rate -of csv=p=0 "work/$name.mp4"
    ffmpeg -nostdin -v error -y -i "work/$name.mp4" -pix_fmt gray -f rawvideo "work/$name.gray"
done
python flicker.py
```

## どこまで確認したか

- [入力一覧](使った部品.csv) と [利用条件](SOURCES.md)。形のあるノードのうち元の部品は順に41/42、45/47、48/48。追加したのは火と水。糸は同じ糸の一部を延長。置き場所ごとに人が立てる点を一つずつ記録。椅子は使用中。
- [検査](検査.csv) は浮き、重複面、深い侵入、動きの異常と時代外れの物の検出数。服35 mm、肌15 mmを超える硬い物への侵入は、0・23・45・73・104コマの2組と静止1点で0。糸と生地は軟らかい物として分類。静止の欄は時間の検査対象外。GLB の空ノードは関節位置の目印。ローカルで読み込む自作ライブラリは表示用と食卓の変換用の2つ。
- [組み合わせ](assembly.csv) は人ごとにまとめた三角形と、物ごとの三角形の交差を数える。人同士も対象。軟らかい物を含む全169組で0。糸と針の接続や家具の継ぎ目、同じ人の衣服の内側はこの数に含まない。立ち位置に高さ1.7 mの空間を取り、足と床の差、カメラ中心の奥行きを検査。
- [接触](contact.csv) は物の両側から頂点と三角形の距離を取り、最小距離の上限を mm で示す。side は境界から見て X の負側が −1、正側が 1、分割なしが 0。両手と生地、壺、針の隔たりは最大0.214 mm以内。平面が重なっただけの接触は交差に数えない。
- [速度](timings.csv) と [動画](video.csv)。CPU上の読込と描画準備は1枚0.13秒以内。2本計240コマで強い点滅と1コマの飛びは検出0。これは個々の視聴者の安全を保証する試験ではない。
- 同じカメラでの[1回目](round1/比較.md)、[2回目](round2/比較.md)、[3回目](round3/比較.md)。見本の pairs.jpg は順を隠して左右を混ぜた。初見の人の選択と年代・場所・作業の読み取りは未確認。

## 弱い所

1. 腕と指は止まっている。手を持ち替える途中の接触は再現していない。
2. 水が連続した細い流れのままで、杯の水位は変わらない。
3. 網の端の垂れと子どもの襟足が規則的。布の染色や器の年代には推定がある。

作り直す手順は [直し方](直し方.md)。
