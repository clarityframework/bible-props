# 道と野営地

単位 m、+X が東、+Y が進行方向の基準、Z が上。各 GLB は独立した場所。Blender で「ファイル → インポート → glTF 2.0」を選ぶ。遠景を含むので、原点に寄るか札の `views` から視点を取る。カメラのクリップ終端は 6000 m を目安に設定する。

|形|近くにあるもの|札|
|---|---|---|
|[wild](assets/wild.glb)|層状の岩、谷を蛇行する踏み跡とアカシア|[荒れ野](wild.part.json)|
|[via](assets/via.glb)|多角形の舗石、縁石、並木、円柱形の里程標|[石道](via.part.json)|
|[passage](assets/passage.glb)|右に岩壁、左に谷を望む山道|[峠](passage.part.json)|
|[ferry](assets/ferry.glb)|両岸の木道、浮き材を組んだ渡し、引き綱、葦|[川](ferry.part.json)|
|[snow](assets/snow.glb)|積雪面、暗い踏み跡、岩に残る雪|[雪道](snow.part.json)|
|[camp](assets/camp.glb)|一家の天幕と寝床、炉、荷車、鞍、杖、革袋、担ぎ荷、つなぎ場|[野宿](camp.part.json)|
|[assembly](assets/assembly.glb)|中央の通り、5列各10張り、10か所の火|[大規模野営](assembly.part.json)|
|[post](assets/post.glb)|左に宿場、右に検査台と門外の列、奥に門|[関所](post.part.json)|
|[spring](assets/spring.glb)|泉とナツメヤシ、枯れ井戸、積み石の祭壇、道端の墓|[水場](spring.part.json)|

[通路の幅と長さ](lanes.csv) ・ [10人分の足元](feet.csv) ・ [画角](sights.csv) ・ [作例番号](views.csv) ・ [資料](SOURCES.md) ・ [検査と限界](notes/doorway.md) ・ [直し方](直し方.md)

## 実行

Linux、Python 3.12、NumPy 2.3.5、SciPy 1.17.0、Pillow 13.0、make、C++17、OpenMP、Embree 4 の開発ファイルと共有ライブラリを用いた。生成時に通信はしない。このディレクトリを作業場所とする。最初の2行で同梱データを検査できる。

```sh
make
OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 python verify.py
OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 python render.py stills
OMP_NUM_THREADS=4 python bench.py
```

`stills` に1920×1080の36枚と対応表、`pictures` に宿の戸口の寸法見本7枚ができる。上書きはしない。形だけを再生成する時は既存の `assets` を退避して `python render.py assets` を実行。既定値や札を修正した場合は、その後 `python verify.py --write` で札と実測表を更新し、引数なしでもう一度検査する。既定の形を一つだけ使う例を示す。

```python
from places import build
from view import pack, draw
from angles import camera
s = build('wild', seed=19)
print(s.stand[0], s.ground(*s.stand[0][:2]))
image, seconds = draw(pack(s), camera('wild'), 'dust', 960, 2, 3, s.lights)
image.save('valley.jpg', quality=92)
```

時刻は `morning`、`noon`、`evening`、`moon`、砂塵は `dust`。各札の太陽方向は朝の値。`lens` は横幅36 mmに対する焦点距離。`stand` は足裏の中点の X、Y、+Y から反時計回りの向き。地面は呼び出したオブジェクトの `ground(x,y)` で得る。舗石の目地の深さは [実測表](lanes.csv) を併用する。GLB 内の座標変換は (X,Z,−Y)。野営では `wick-N` が点光源で `flame-N` が形。ほかの場面には環境光と平行光を設定する。空と大気の配色、砂塵、細部の質感と反射は専用描画の効果。

## 見分け方の確認

全景01～22は順番を混ぜた。初見の人には01、03、10、11、17、19だけを番号で見せ、各画像が荒れ野・石道・峠のどれかを記入してもらう。照合は回答後に行う。23～26が月夜、27～32が里程標、荷車、鞍と水袋、炉、つなぎ場、井戸の寄り。10と33～36は同じカメラの朝、昼、砂塵、夕方、月夜。
