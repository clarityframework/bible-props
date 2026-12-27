2026-12-27T03:03:37Z
521b7e2c

外形、材質、照明、配置、寸法検査まで完了。残りは1920×1080の比較と接写の梱包、描画時間の追記。
README.md の環境を用意し、次の順で出力する。

```sh
make
python src/check.py
python src/render.py --samples 7 --ao 10
python src/pack.py
```
