# 遠くから見る六つの情景

`assets` の GLB は配置済みの静止形。メートル単位、Y が上。照明を調整して読み込む。舞う砂、煙、空、歩行、動く布や壁を過ぎる影は下の描画器で作る。人物への暴力を描く部品はない。

|組|キー|2枚の違い|
|---|---|---|
|1|siege|丘から見た三重の防御線と攻城塔、夜の火と煙|
|2|march|砂煙の中の五列、旗と槍先|
|3|street|旗と履物、戸が開いたままの奥と消えた火|
|4|ranks / runners|画面外の隊列と逃げる人を同じ壁に投影|
|5|flight|49人の列、子どもや杖を使う人の荷姿|
|6|square / ashes|無人の広場の前後を同じ位置から見る|

## 作り方

Linux、Python 3.11 以上、NumPy、SciPy、Pillow、C++17、OpenMP、Embree 4 のヘッダーと共有ライブラリ、make を使う。動画の変換には FFmpeg と libx264 が必要。以下は本フォルダから行う。Embree が標準の検索先にない場合は CPPFLAGS と EMBREE で指定する。

```sh
python -m pip install numpy scipy pillow
make
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
python verify.py
python stills.py --group 2
python bench.py
python animate.py march | ffmpeg -f rawvideo -s 960x540 -pix_fmt rgb24 -r 24 -i - -an -c:v libx264 -crf 17 -pix_fmt yuv420p march.mp4
mkdir trial
(export PYTHONPATH="$PWD" && cd trial && python -m build)
```

`stills.py` の組を省くと全12枚を生成する。`animate.py` は siege、march、flight、ranks、runners のうち1つを指定し、標準出力へ4秒分を送る。`build.py` はキーを並べるとその分だけを書き出す。同じ名前の GLB があれば停止するので空の出力先を使う。

```python
from tableau import make, ground
from frame import batch, shot
s = make(kind="march", clock=0, seed=70, count=None)
image, seconds = shot(s, i=0, clock=0, geo=batch(s), width=960, aa=1, rays=3)
image.save("test.png")
print(seconds, ground("march", 0, 0))
```

コードと札は Z が上。`clock` は秒で 0〜10、`count` は既定人数以内。動かす時は make と shot に同じ秒を渡す。`i` はゼロ始まりの画角番号。各札の lens は幅36 mmの画面で換算した焦点距離。札の引数はリテラルとして読み取る。`verify.py` は札から再生成し、形と地面、光源、見え方を照合する。検査は通常の Python で実行し、最適化による assert の無効化を避ける。

## 検査

|画角|背景のみ|500人|中央値の比|
|---|---:|---:|---:|
|0|1.080 秒|1.362 秒|1.261|
|1|1.203 秒|1.622 秒|1.348|

`time-0.csv` と `time-1.csv` は同じ地形と光で各5回、順を交互に変えた。CPU 4 スレッド、1920×1080、aa=1、rays=5、空間分割の構築を含む。背景396,480三角形から1,348,036三角形へ増加。形の生成と配列化は別に初回0.548秒と0.717秒。保存や動画圧縮も描画比から除いた。行進は23種の形を混ぜ、前後・左右で型の一致がないことを検査した。

- `views.csv` は8部品計16か所に身長1.70 mの人を立て、靴底誤差最大0.2392 mm。14画角の中心と周囲計9方向の手前の遮り、低解像度の明暗差も検査した。60 mは探査限界。
- `models.csv` は8点とも glTF Validator のエラーと警告が0。Blender 4.3.2 で全点を読み込み、最大7,706,396バイト。
- `motion.csv` は3本とも24 fps、96コマ。復号したRGBの重複0。連続2枚で線形輝度差0.1以上の場所は最大12,624画素。これは変化量の記録で、光刺激の安全性を認証するものではない。
- 既存の椅子の標準例も別作業場所で表示・形状検査に通った。上記の生成には建築用の三角形メッシュを使う。

## 制約の大きい順

1. 初見の第三者の反応は未測定。番号だけを見せ、各組で「何が起きたと思うか」「避けたい描写があったか」を自由回答で記録してから表と照合する。広場の背景事情は特に読み取りにくい。
2. 地形と城壁は縮約し、異なる時点の工事を並べた。時期と根拠は [資料表](SOURCES.md) に記した。
3. 遠景用の人物、木、旗は寄ると角が見える。歩行は周期運動で、全身の接触や布の物理は解いていない。変更の手順は [直し方](直し方.md) を参照。
