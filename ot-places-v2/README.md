# 柱頭・釉薬・織物と壁面の彫り

6つの建物をメートル単位で収録。形だけを見るには `assets` の GLB を開く。[19組の比較画像](preview/ot-places-v2.zip) はすべてコードで作った。展開し、まず `index.html` を開くと7枚の絵を説明なしで見られる。回答はその画面内だけに残る。`before` と `after` では同名の絵が同じ画角、同じ時刻、同じ光で対応する。各1920×1080画素。

|模型 / 位置表|GLB|比較用のカメラ名|
|---|---|---|
|[スサ](susa.part.json)|[柱廊](assets/susa.glb)|pair 双牛と梁、head 巻き毛と角|
|[バビロン](babylon.part.json)|[青い門](assets/babylon.glb)|aurochs 牛、lion 獅子、dragon 竜、glance 目地の斜め寄り、outside 門の全景|
|[幕屋](tent.part.json)|[囲いと内部](assets/tent.glb)|kneel 箱、curtain 幕、weave 天幕|
|[神殿](temple.part.json)|[本殿と庭](assets/temple.glb)|support 水盤正面下、sea 全体、outside 玄関、inside 金の床|
|[エジプト 前1450年頃](egypt1450.part.json)|[多柱室](assets/egypt1450.glb)|words 右壁の手前、columns 右壁、left 左壁、rear 奥壁|
|[エジプト 前1250年頃](egypt1250.part.json)|[多柱室](assets/egypt1250.glb)|columns 右壁。ほかの3方向も呼び出せる|

## 1つ作る

Linux、Python 3.12、g++ で確認。GLB だけなら下の最初の4行までで動く。画を描く場合は Embree 4 の開発用ヘッダーとライブラリ、OpenMP、make を用意する。ディレクトリをこのファイルの位置に移して実行する。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python build.py susa
make
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
python build.py tent --shot curtain --time day --width 1920
python build.py babylon --shot glance --time evening
python build.py temple --shot inside --time night
```

結果は `output/`。ヘッダーが別の場所にある場合は `make CPPFLAGS=-I/opt/embree/include EMBREE=-l:libembree4.so.4` のように指定。GLB は Y 上向きで、画像も材質も内部に格納する。繰り返しの彫刻には同じメッシュを使っている。形状の反転を含むノードの行列と UV の繰り返しを読めるビューアを使う。

```python
from build import build
s = build("temple")
z = s.surface(1.32, -7.04)
eye, look, angle, lamp = s.shots["sea"]
```

- コードと位置表は Z 上、X は正面から右、Y は建物の奥。GLB への変換は (x,z,−y)。`size_m` は遠景用の地表を含む。`surface` は立ち位置周辺で中庭の高さを返す。高さ ±20 cm の範囲だけを探す。向き0°は −Y、反時計回りが正。座れる場所は未指定。
- 位置表の `lens` は横36 mmでの焦点距離。表の dusk は描画時の evening。照明は実装の昼の光源方向と灯芯の位置。近景補助光の強さは `s.shots` の4番目に保持。GLB は形と材質用で、組み込みの CPU 描画と同じ照明には別途設定が必要。
- `build("tent", cubit=0.4572, seed=8, revision=1)` で前版の形に戻せる。キュビトは幕屋と神殿に適用。位置表、検査表と書き出し済みの GLB は既定値用。

## 再検査

```sh
python audit.py
python compare.py
python cards.py
python details.py
npm install --no-save --prefix work/tool gltf-validator@2.0.0-dev.3.10
NODE_PATH="$PWD/work/tool/node_modules" node gltf.cjs
```

|検査記録|実施内容|
|---|---|
|[既存寸法](dimensions.csv)・[GLB](checks.csv)|幕屋と神殿は0.445、0.4572、0.525 mの3通り。計889件で最大差0.133337%。再生成したバイト列、30,000,000バイト以下、埋め込み、金属、釉薬も検査|
|[前版](baseline.csv)・[新旧の表](comparison.csv)|前版6点を再現しハッシュを照合。変更外16,481片の頂点・法線・面・色・材質・所属と灯火の座標が一致。部位ごとに変更外と変更部分を分けて集計。同じ部位名でも行が異なる。三角形数は共有形を展開した生成時の値|
|[視線と足元](sightlines.csv)|6枚の位置表を読み込み、19方向の最初の交点と、開口の左右4点を照合。身長1.7 mの人形6体を置き、実メッシュで両足と足元の面の距離を測定。最大の足元誤差は0.085 mm。周囲も8段×12方向で確認|
|[個別検査](details.csv)|梁の下端、浮き彫りの突出量と目地、両翼の接点、織物、牛と器の接触、敷石の境界、彫り込みを検査|

## 残る弱点の順

1. 初めて見る2人に動物名と第一印象を答えてもらう確認は未実施。特に竜は角と尾と細い首が小さい画角で読めるかが残る。判定は2人が全種を当て、玩具・折り紙・虫に見えないこと。数値表に人の評価は含めていない。
2. 斜光では青い釉薬や金の輪郭に細い段差と粒が出る。獣の毛や顔の彫りは図案化した。織物の重複検査は刺繍を施した面が対象。その他の上掛けは前版の折り返しを維持している。
3. 柱頭と顔のない像の細部、古代語の配列は推定。文字は上から語ごとに読む。建物に実在した銘や連続した文章を示す資料には使えない。

[出典と利用範囲](SOURCES.md) ・ [銘の読みと位置](inscriptions.csv) ・ [直し方](直し方.md)
