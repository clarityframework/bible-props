2026-12-27T11:18:19Z
4e07bd85

作業中のフォルダは rome-1c-4c-v1。両年の10区画ずつの生成コードを保存。初回の広場・路地・橋・墓・室内を描画し、窓の発光と寝台の布、護岸を修正した。

- Python 3.12、Embree 4 の開発環境、OpenMP と C++17 を準備。python3 -m pip install -r requirements.txt の後、sh compile.sh、python3 src/surface.py、python3 src/fabric.py、python3 compile_city.py で再生成。python3 shoot.py arena312 forum64 river64:water:2 で試写。
- 競技場の見え方、広場の浮彫と人物を直し、GLB の検証、札の呼び出しと寸法、碑文と年代、前後の画像比較、資料と手順、見本 ZIP を仕上げる。資料は発掘公園の Forum と Colosseum、Met 247017・287957・268995、古代の碑文、各建物の年表を参照。見本に写真は含めない。
