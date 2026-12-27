# 灯火のある三つの建物

Blender の「ファイル → インポート → glTF 2.0」から、次のうち一つを開く。各ファイルに形・色・法線・点光源が入っている。床の位置や原点は建物ごとに独立。長さは m、角度は度。表と Python は Z 上、GLB 内部は (X, Z, −Y)。カメラ位置は各札の `views` にある。レンズは横幅36 mmに対する焦点距離。

|開くもの|組み方|札|
|---|---|---|
|[upper](assets/upper.glb)|2階床は3.12。中央に配膳用の空間を取り、奥5席、左右4席ずつ。戸の外に踊り場、石段、夜道。洗い場は入口左手|[upper](upper.part.json)|
|[court](assets/court.glb)|柱と紫の幕の間は3.12、粗石のアーチの間は0。2階と1階を切り替えて使う|[上](waiting.part.json)と[下](stone_room.part.json)は同じ建物の別の階|
|[shutter](assets/shutter.glb)|床0。閂と小窓、木箱二つと筵、壁際の一灯|[shutter](shutter.part.json)|
|[service](assets/service.glb)|卓上の拡大用。上面0。`winecup`、`breads`、`greens`、`waterjug`、`lucerna`に分かれる。単品を移す時は炎と灯も選ぶ|[service](service.part.json)|

`wick-N` と `flame-N` は同じ番号が対応する。GLB は全灯。点光源拡張 KHR_lights_punctual が無効なビューアでは環境光を設定する。作例の描画は下の専用レンダラーで行う。外の光、空気、露出、木目の細部や床の反射はビューアで異なる。人型は腕と光の確認専用で、納入形状に含めていない。

## 再生成と検査

このディレクトリで実行する。Linux、Python 3.12、NumPy 2.3.5、SciPy 1.17.0、Pillow 13.0 で検証。形の生成だけなら C++ は不要。光線検査と作例には C++17、OpenMP、Embree 4 のヘッダーと共有ライブラリ、make を使う。外部サービス不要。`assets` を作り直す場合は、同梱のものを退避し、出力先が存在しない状態で `python build.py assets` を実行する。画像の出力先も同様。

```sh
make
OMP_NUM_THREADS=4 python cards.py
python audit.py
OMP_NUM_THREADS=4 python build.py stills
python compare.py
OMP_NUM_THREADS=4 python bench.py
```

`cards.py` は5枚の札の既定呼び出し、床・座面・視線と GLB 内の灯を検査。`audit.py` は [13席の寸法](reach.csv) と [光路](lighting.csv) を再計測。`stills` の01～15は場所と時間を伏せた並び。初めて見る人にはこの15枚だけを渡し、同じ場所を3枚ずつ選んでもらう。16～23は器、食物、洗い場、戸、席。24、25は人型による確認。対応は [一覧](views.csv)。`bench.py` は卓の寸法を3条件の光、寄り、3種の寸法変更で確認する。

一枚だけ描く場合は次の通り。

```python
from rooms import upper
from catalog import render, pack
room = upper()
im, seconds = render(room, pack(room), 'upper', 'late', 960, 2, 4)
im.save('sample.jpg', quality=94)
```

[検査と限界](notes/lowtable.md) ・ [資料と条件](SOURCES.md) ・ [直し方](直し方.md)
