2026-12-27T10:44:44Z
7cc01b9e

施工中の範囲は jerusalem-1c-v2。基準版は d88fc9a5。生成コードと石目地の調整値を保存した。

- Linux と Embree 4 開発用ヘッダが必要。フォルダ内で python3 -m pip install -r requirements.txt 。export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 。mkdir -p textures と sh compile.sh の後、python3 src/surface.py と python3 src/paving.py 。python3 build.py で全体を書き出す。
- 住宅街、神殿、路地、市、邸宅、天幕を変更した。python3 exposure.py で土の割合と道の見通しを集計。python3 contact.py で全体の面同士を検査。残る箇所は python3 joints.py --cached と再生成を行って確認。柱や石段で寸法が崩れないよう注意。
- 最後に基準版との比較表、接地、札、画像の比較、手順の更新と見本 ZIP を仕上げる。
