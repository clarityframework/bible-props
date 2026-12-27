2026-12-27T12:16:40Z
a12b6f0a

medieval-v2 に建築15点、植栽、青果、写本、回廊、接合部を作り、glb に生成した。接合部の支えと重なりを10µm単位で検査。形式検査でエラー・警告0。
Linux、Python 3.12、NumPy、Pillow、SciPy、Embree 4 開発版、C++17 と make。medieval-v2 で make、export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4。python3 audit.py --full、python3 review.py、python3 build.py all。seating は元の座標が一致する場合に使う仕口位置で、build.make の refit=True で再計算できる。
比較元は同じリポジトリ 588ba83075f9c8d352d9232f481d8f0d2910acf0 の medieval-v1。prior に用意し、make。python3 details.py prior work/prior 1920 と python3 details.py . work/latest 1920 で接写を撮る。
残りは納品GLBからの再検査、札、比較表、前後の画像検査、資料・使い方・直し方・弱点とZIPの仕上げ。
