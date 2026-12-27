# 二人のいる場所

[試写ZIP](preview/twenty.zip)を展開して index.html を開く。A と B の順は場面ごとに無作為。絵を押すと原寸と2倍を切り替えられる。「版を表示」で左右の出どころが分かる。選択は画面を閉じると消える。集計済みの投票はない。

[原画と3回の比較](compare.html) はこのフォルダを丸ごと保存して開く。原画は元の部品の構図。合成3回は視点・注視点・焦点距離と時刻を固定した。静止画は1152×648、2秒の時点。動画は03、11、18の3本、各5秒、768×432、24コマ毎秒、無音。

## どこに何があるか

|場所|内容|
|---|---|
|[使った部品.csv](使った部品.csv)・[出どころ](SOURCES.md)|元のファイル、枝、コミット、使用条件。14枝中13枝が前回の組立で未使用|
|[cards](cards)・[scenes](scenes)|元の納品ごとに1枚の札と、20場面の配置。単位はm、上は+Z、正面は−Y。向きの角度は真上から反時計回り|
|pair01.part.json ～ pair20.part.json|組み上げた場所の呼び出し、寸法、立ち位置、視点。立ち位置は今いる二人の差し替え用。12には座面もある|
|[1回目](round1/ちがう所.md)・[2回目](round2/ちがう所.md)・[3回目](round3/ちがう所.md)|各回20枚、接地と動きの contacts.csv、形と視認性の review.csv、直した所と制限|
|[時代の照合](results/時代.csv)・[動画の集計](results/motion.csv)・[全コマ](results/frames.csv)|目で見た範囲と、復号した動画の測定値|
|[直し方](直し方.md)|立ち位置、材質、光、動作、部品の追加、入力の再変換|

旧約01～04、1世紀05～10、4世紀11～13、中世14～15、宗教改革16～17、現代18～20。どの場面にも服を着た二人がいて、姿勢や手が変化する。元の場所、体、服、動きを [sources](sources) に格納した。前回の組立で課題だった異なる部品の合わせ目を、足場、軸、物との接触、暗部の見え方から見直した。

## 最初の一枚

Linux x86-64、Python 3.12、[依存パッケージ](requirements.txt)、GCC の C++17 と OpenMP、Embree 4 のヘッダと libembree4.so.4 を使う。ここを作業ディレクトリにする。入力は同梱で通信も鍵も不要。CPU用。動画を扱う時だけ FFmpeg と ffprobe、libx264 が要る。

```sh
export PYTHONPATH=.:src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
sh compile.sh
python test_cards.py
python test_delivery.py
python draw.py 3 1152 work/pictures 11
python test_parts.py
python audit.py 3
```

draw.py の引数は版、幅、出力先、任意の場面番号の順。幅は16の倍数で指定する。最後を省くと全場面を描く。場所を直接使うには次のようにする。

```python
from parts import room, ground
s = room(12)
x, y, _ = s.d["actors"][0]["position_m"]
print(ground(s, x, y))
mesh = s.world(48)
```

mesh の各要素は役割、材料名、材料情報、頂点配列、三角形の頂点番号。頂点の先頭から位置3、法線3、UV2、線形色3、接線4。地面の問い合わせ範囲は札の立ち位置付近と12の椅子付近に限る。光線判定の状態をプロセス内で共有するので、複数場面を並行して扱う時はプロセスを分ける。

## 形と試写の作り直し

```sh
python build.py 3 work/export/scenes work/poses
python movie.py
python check_movie.py
python pack.py
```

- build.py は動く GLB 20個と、0、30、60、90、120番の姿勢を固定した100個を別々に書く。約1.2 GBの空き容量を用意する。末尾に場面番号を並べると対象を絞れる。GLBは検査と組み込み向けに+Y上、頂点色、変形、追跡点を収録。陰影、布の画像、波の反射は draw.py で見る。
- 任意の形式検査は Node.js と gltf-validator 2.0.0-dev.3.10 を解決できる環境で `(cd work/export && node ../../validate.cjs)`。数は順にエラー、警告、情報。追跡点は形のないノード。
- 動画で特定の1本を作り直すなら `python movie.py 11`。pack.py は round1、round3 の画像と work にある3本をそのまま格納する。画像も更新する時は draw.py の出力先を該当する回に合わせる。
- 版1と2に固有の配置と光の差は history に保存した。検査の再現時は audit.py の版も合わせる。実行時に表を更新するため、比較を残すなら作業用の複製を使う。

## まだ弱い所

1. 16と17は衣装用の木の試着体。顔に表情がない。05～13は同じ二人で、口や指の細かな芝居は付けていない。
2. 07と17は台と荷が手元を隠す。06は柱廊に絞り、04の遠い彫り物、05の草と葉を減らした。10の遠岸の端は画角向けに高さを変えた。
3. 交差の深さは離散した5時点で調べた。薄い板や服の内側の小さな接触は残り得る。時代の照合は資料と画面の範囲。第三者による比較は未実施。
