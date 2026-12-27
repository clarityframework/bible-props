2026-12-27T11:49:07Z
58d53cc0

journeys-v2 に9か所の生成コード、GLB、札、比較記録を保存。前版は同一リポジトリの 629783cd26d62947c6223e71b58172af1ffe20d1 にある journeys-v1。前版を prior に展開し、双方で make、python3 verify.py、python3 render.py stills を実行する。Linux、Embree 4 の開発環境、C++17、OpenMP、Python 3.12、requirements.txt が必要。make EMBREE=-l:libembree4.so.4 でライブラリ名を指定できる。export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 を使う。

初期検査は90か所の足元、GLB 9個、変更しない40組の比較を通過。python3 parity.py で再確認できる。資料と弱点は SOURCES.md、弱い所.md。
残りは前後の接写と見本の最終検査、使い方と修正手順の仕上げ。python3 details.py prior work/before、python3 details.py . work/after、python3 pack.py prior、node check_gallery.cjs。zip の画像を拡大して確認する。
