# 裂ける幕、日中の減光、落石、室内の揺れ

時間を秒で指定できる、遠景と中景向けの部品。すべてコードで作図。再生見本は `preview/` の ZIP 内、無音、768×432、24 fps、強さ2、種87。検査用に幅1920の静止画6枚も収録した。

|名前|長さ|見えるもの|
|---|---:|---|
|whole|7秒|上端から下へ開く18 mの幕。外側の襞に布が寄って、一度戻って止まる|
|threads|7秒|同じ幕の裂け目と残る糸束|
|noon|120秒|第6時から第9時相当。40秒ずつ3段、空と地表を減光。灯の出力は一定|
|split|6秒|割れた面が離れ、小石が落ちて跳ね、粉じんが風に乗る|
|fixed|6秒|振り子の灯、水面、椅子と立つ人。視点固定|
|moving|6秒|同じ時刻と動きで視線も少し振る|

`detail1..6.jpg` は順に、ほつれ・裂け目の先・減光後の灯・粉じん・つり灯・水面。画の限界と比較元は [notes/gateway.md](notes/gateway.md)、動かし方の変更は [直し方.md](直し方.md)、復号後の全コマの検査は [明滅.md](明滅.md) 参照。

## まず1コマ

Linux、Python 3.13、NumPy 2.5、SciPy 1.18、Pillow 13、C++17 と OpenMP、make、Embree 4 のヘッダーと共有ライブラリ、動画用に FFmpeg / ffprobe と libx264 を使用。ここを作業ディレクトリにする。標準外の場所にヘッダーがある場合は make に CPPFLAGS=-Iパス を渡す。共有ライブラリ名が違えば EMBREE=-lembree4 を渡す。

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
make
python - <<'PY'
from PIL import Image
import movie
a = movie.frame("whole", 2.6, level=2, seed=87, width=1920)
Image.fromarray(a).save("sample.png")
PY
python cards.py
```

`movie.frame(name, t, level=2, seed=87, width=768, aa=2, ns=2)` は高さが横の9/16の8ビットRGB。幅は16の倍数で使う。時間は0から表の長さまで。弱中強は1、2、3。形だけなら `movie.evaluate("split", 1.8, level=3)` で辞書が返る。Z上向き、m、vertices の列は位置3、法線3、材質番号、濃淡、材質の座標3。faces は0起点の三角形、camera は視点・注視点・横36 mm相当の焦点距離。sun は光源方向、irradiance は日光だけに掛ける。各札の呼出しを実行して寸法、始中終の視線を検査する。配置用の床や席を公開しない動きと空の札なので stand、seat はない。

## 全部作る

次を Bash で実行する。各動画の描画と復号には数分ずつ見込む。4コア相当で whole 178秒、noon 83秒、fixed 128秒、moving 150秒の例。実行時にほかの処理も走っていた。動画を変更したら検査も再実行する。

```bash
set -eo pipefail
make
make out/measure
mkdir -p measured
python tracks.py
python gallery.py
for name in whole threads noon split fixed moving
do
  python movie.py "$name" 2 87 768 | ffmpeg -y -v error -f rawvideo -pixel_format rgb24 -video_size 768x432 -framerate 24 -i - -pix_fmt yuv420p -threads 2 -c:v libx264 -crf 18 -movflags +faststart -an out/"$name".mp4
  ffmpeg -v error -threads 2 -i out/"$name".mp4 -f rawvideo -vcodec rawvideo -pix_fmt rgb24 -threads 1 - | out/measure > measured/"$name".csv
done
python safety.py
python cards.py
```

## 点の動き

```python
import numpy as np
with np.load("points/level2.npz", allow_pickle=False) as d:
    p = np.cumsum(d["cloth_delta_mm"], axis=0, dtype=np.int32)*.001
    tips = np.cumsum(d["ends_delta_mm"], axis=0, dtype=np.int32)*.001
    print(d["t"][60], p[60, 0, :, 0], d["angles"][60])
```

- level1〜3 共通。時刻は24 Hz、最終コマは終了の1/24秒前。位置は xyz。t に対する幕の中立面は168×左右2×縦197×横90×3。上から下、中央から外。糸先は168×2×588×3。最初に絶対値、次から差分、整数mm。各軸の丸め約0.5 mm以内。精密な動きは tracks.cloth_points から直接得られる。
- fixed_t に対して jar は水面、lamp / chair / person は形の一部を追う代表点、angles は灯・椅子・人の傾き・視線の振れ（rad）、look は moving の注視点。固定版では視線の振れを使わない。
- split_t に対して rims は両側の割れ口、stones、radii、spin は石の中心・半径・回転、dust、dust_shape は粉じんの中心とその広がり等。noon_t に対し irradiance は昼光の強さの比。布以外の座標は差分にしていない。
- tracks.py は同じ種で再計算した全コマの点を完全一致で検査する。丸める前の幕35,460点と糸先1,176点で、連続する2歩がともに1 cm超で方向の余弦が−0.75未満の急な折返し、各軸の1または2コマ幅の変位の積が連続2回 −(0.5 mm)² 未満になる振動を調べる。3段ともどちらも0、末尾12コマの最大残り移動0 mm。中央が1 cmを超えて開いたのは上端13、下端71コマ目（0始まり）。最大歩幅と加速度も points/checks.json に保存した。
