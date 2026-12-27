2026-12-27T11:49:07Z
58d53cc0

journeys-v2 に9区画の改訂コードを保存。通路の植生、道、岸、峠、天幕の試写を終えた。作業元は同じレポジトリの 629783cd26d62947c6223e71b58172af1ffe20d1 にある journeys-v1。

- Python 3.12、Linux、Embree 4 の開発環境、C++17、OpenMP を用意する。python3 -m pip install -r requirements.txt と make。export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 のあと python3 render.py assets、python3 verify.py --write、python3 verify.py、python3 render.py stills で生成。前版でも make EMBREE=-l:libembree4.so.4、python3 verify.py、python3 render.py stills。
- 地表と岸の位置・水深、天幕・落石の検査、変更していない部品の数と寸法、確認表、資料、手順、前後比較の ZIP を仕上げる。前版の角度を維持。見比べた資料は Met 260957・266375・438816・416047・376799。写真は収録しない。
