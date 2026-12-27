# 二人のいる場所

[比較](compare.html)・[入力一覧](使った部品.csv)・[原画の出所](original/参照.csv)・[初回の測定](round1/ちがう所.md)

Python 3.12、NumPy、SciPy、Pillow、C++17、OpenMP、Embree 4 を用意し、ここで次を実行する。CPUのみ。入力は同梱。上がZ、1が1 m。GLBへの書き出しだけは上をYに戻す。

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
sh compile.sh
python draw.py 1 1152 work/pictures
python build.py 1 work/set/scenes work/static
python test_parts.py
```

2回目の途中版。[修正と再測定](round2/ちがう所.md) も参照。上のコマンドの版番号を2にして再生成する。
