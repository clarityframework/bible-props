# 岩窟の朝、土の門、灯の列

`assets` の GLB はそのまま開ける。人物は衣と合わせた固定の姿勢。門では日除けと火、夜の柱廊では火が動く。追加の光は描画時に計算する。実行時の通信やモデルの取得は不要。

| GLB | 画面 | 画角と光 |
|---|---|---|
| cross | 縁に立つ二人と三重の十字 | 27mm相当、朝の斜光 |
| oasis | 門を見上げる旅の修道士 | 31mm相当、夕方 |
| white | 白い長衣の六人と油灯 | 22mm相当、夜 |

## 同じ画面を出す

Linux、Python 3.11以上、NumPy、Pillow、GNU Make、C++17、OpenMP、Embree 4 のヘッダと共有ライブラリを使う。このフォルダで実行する。環境により `make EMBREE=-lembree4` とする。

```sh
make
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
python verify.py
python build.py draft
python build.py draw --pass-number 3
python freeze.py
```

`work/draft` は横640、`work/pass3` は横1280。`work/baked` に2場面各5時点の形を保存する。静止画の見比べは [初回](round1/比較.md)、[第2回](round2/比較.md)、[第3回](round3/比較.md) の横の画像を使う。いずれも同じカメラ。初回と第3回を左右ランダムにした見本は別添。選択、時代、場所、行為を初見の人に聞く試験は未実施。

## 動画の再生用ファイルを作る

Bash、FFmpeg、ffprobe、libx264 を使う。1本につき24コマ毎秒で120コマ。色を変換した後に再読込して検査する。最後から先頭も含む。無音。

```bash
set -e -o pipefail; mkdir -p work;for name in oasis white;do
    python build.py film "$name" | ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt rgb24 -video_size 640x360 -framerate 24 -i - -an -pix_fmt yuv420p -c:v libx264 -preset fast -crf 1 -bf 0 -x264-params no-fast-pskip=1 -threads 2 -movflags +faststart "work/$name.mp4"
    ffprobe -v error -show_entries stream=nb_frames,duration,width,height,r_frame_rate -of csv=p=0 "work/$name.mp4"
    ffmpeg -nostdin -v error -y -i "work/$name.mp4" -pix_fmt gray -f rawvideo "work/$name.gray"
done
python flicker.py
```

## データの読み方

配置表はメートルで上が Z。GLB の (X,Y,Z) を (X,−Z,Y) に変換。`at` は配置の原点、`scale` を掛けてから `yaw_deg` で Z の周りに回す。元から世界座標で置かれた建築は原点が共通。大きさは各 GLB の位置配列と倍率から得る。札の `size_m` は地形の底を含む全体。`light.sun` は光源へ向く方向。点光源は灯芯の中心。画角はフィルム幅36mm換算。`layout.make('white')` などで GLB のパスが得られる。

[検査結果](検査.csv) ・ [接地と交差](assembly.csv) ・ [準備時間](timings.csv) ・ [動画検査](video.csv) ・ [出典と条件](SOURCES.md) ・ [直し方](直し方.md)

## 残る弱点

1. 衣は長衣の共通形を転用している。地域や年代を裁断だけで特定しにくい。
2. 門の奥の山の縦筋が強く、夜の奥の二人は背中が重なる。
3. 動きは日除けと灯火と光。人の歩行や呼吸、手元の所作は含まない。

## 検査の範囲

独立の形と動きの検査で、地面まで支持が届くか、異素材の面が重なるか、姿勢の飛び、足、膝、手首と指に異常が出ないかを確認した。動きは末尾の接続点を含む121時点。物と体は別に 0、23、45、73、104 コマの形に固定し、肌15mm、衣35mmを超える侵入を検査した。靴は衣の扱い。静止場面は1点。`static` は動きの検査の対象外。関節位置の空ノードは検査用に残した。glTF のエラーと警告は0。時代については元の部品と拡大画面を照合し、明確な異物を数えた。数値の0は検査で見つからなかった意味で、史実の保証ではない。
