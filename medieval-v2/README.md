# 中世西欧の建築と手仕事

建物と地面、小道具を一緒にした15点。各 GLB は単体で読めます。Blender の「ファイル → インポート → glTF 2.0」で一つ開き、マテリアルプレビューを選んでください。地面は有限で、空、カメラ、光は GLB の外です。ガラスの色が床に落ちる絵を再現するには下の描画器を使います。

| ファイル名の先頭 | 内容 |
|---|---|
| cloister | 回廊の中庭を中心に、井戸、薬草園、東の写字室、西の食堂と共同寝室、北の教会 |
| scriptorium / refectory / dormitory | 同じ修道院全体を、それぞれの戸口を原点に取り直したもの。連結済みなので一つだけ配置 |
| parish / romanesque / gothic | 村の野石の教会、1100年頃の丸いアーチ、1250年頃の尖頭アーチ |
| construction | 工事中の聖堂、足場、踏み車、石工小屋 |
| market / lane / bridge | 青果と豆の露店、木組みの家と樽、石橋と城門 |
| school / farm / merchant | 横棟の板葺きの学校、草葺きの農家、瓦と張り出し階のある商家 |
| ward | 壁を背にした寝台8台、中央の通路と奥の小祭壇 |

## 絵を見る

`preview/medieval-v2.zip` を展開し、`index.html` を開きます。写真の代わりに生成モデルを撮った比較画像56組を収録。境界を動かすか横に並べ、左右の拡大リンクで原寸を開けます。01–03 は市と畑、04・05 は年代別の写本、06–07 は修道院、08・09 は病室、10–13 は門・石・樽、42–51 は二時代の教会です。

初めて見る場合は先に `test.html` を開くと、15枚の変更後の絵を順不同で見られます。時代・用途と違和感を記録した後に題材を表示します。回答は送信も保存もしません。

## 位置を指定する

単位は m。Python、札、検査表は Z が上、+Y が建物の奥です。角度は +Y を 0° とし Z 軸まわりに右手系で回します。GLB 内は (x, z, −y)。`glb/*.json` の cameras は順に視点、注視点、水平画角（度）、昼光の設定値。registration は過去の構図の照合専用です。lights は燭光の位置です。

`*.part.json` ごとに既定の生成呼び出し、地面、足場、視点、寸法、利用の限界があります。size_m は遠景と地面を含む外接箱で建物の寸法は別です。stand は足元の x, y と向き、seat は座板上の x, y, z と向き。ground は原点に近い床面専用で屋根や別階を探しません。views の lens は幅36 mm 換算です。light.sun は最初の昼の視点に対応します。

## 再生成と検査

Linux x86-64、Python 3.12、C++17、make、OpenMP を使用。描画には Embree 4 のヘッダーと共有ライブラリが必要です。形だけなら `make libbonds.so` で足ります。このフォルダで実行します。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
make
python build.py market --geometry --folder tests/fruit
python build.py church --when 1100 --folder tests/early
python build.py church --when 1250 --folder tests/late
python audit.py --full
python verify.py
python inspect_glb.py
python review.py
npm install --no-save --package-lock=false gltf-validator@2.0.0-dev.3.10
node validate.cjs
node check_gallery.cjs
```

共有ライブラリ名が異なる場合は `make EMBREE=-lembree4`。GLB は既存の同名ファイルを上書きしません。繰り返すときは別の出力先を選びます。数値検査は assert を使うので Python の最適化を無効にします。

```python
from build import make
from view import pack, draw
s = make("scriptorium", when=1250)
print(s.ground(0, 1.34), s.routes)
im, seconds = draw(pack(s), s.shots["folio"], 0, 960, 2, 4, s.lights)
im.save("folio.png")
```

変更方法と比較画像の作り方は [直し方](直し方.md)、検査範囲は [検査](検査.md)、根拠と限界は [資料](SOURCES.md) と [弱い所](弱い所.md) を参照してください。
