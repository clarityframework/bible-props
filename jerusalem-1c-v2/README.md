# 1世紀のエルサレム　街区と坂道

城壁の内側、神殿、谷の段道、近景の家と市場を同じ座標で組める3D素材。基準版は [jerusalem-1c-v1](https://github.com/clarityframework/bible-props/tree/d88fc9a5fecd446c19543ef89d48bc1b5bf49ef6/jerusalem-1c-v1)。

[比較見本](preview/jerusalem-1c-v2.zip) を展開し、index.html をブラウザで開く。東、南、上空を含む15視点。昼、夕方、月夜に神殿の朝を加えた46組の画像を、左右の境界を動かして比較できる。「横に並べる」と「版名を隠す」も使える。視点と時刻は views.csv に記載。解像度は1440×810。画像は分割前の状態で before と after にも収録。

## 形を使う

一般の glTF ビューアや Blender では models の8本を同時に読み込む。原点は共通。個別の「中央に合わせる」はオフ。単位は m。最も大きい hills.glb も約20.68 MB。材質と画像は各ファイルに内蔵。太陽、空と灯りは別に設定する。制作座標と札は東 X、北 Y、上 Z。GLB の座標は (X,Z,−Y)。yaw_deg は東から北へ正の角度。

| 読み込む形 | 札の呼び出し | 範囲 |
|---|---|---|
| hills、precinct、courts | `make("city")` | 地形、城壁、街区、神殿外構と内庭 |
| ascent | `make("ascent")` | 池からの道と市 |
| lane | `make("lane")` | 下の町の路地 |
| court | `make("court")` | 上の町の邸宅 |
| gate | `make("gate")` | 北の城門 |
| camp | `make("camp")` | 天幕と炊事場 |

6枚の札は jerusalem-*.part.json。どの呼び出しも8本を組み、指定区画の寸法、立ち位置、カメラを返す。ground は作成後に床高を問い合わせる関数。歩行位置は札の stand と walk.csv の通路を推奨。animal_stand.csv は旧版の動物14頭の場所と向きだけを保存した表。動物と結び綱を除き、杭と柵は残した。

## Python で使う

Debian 13 x86-64、Python 3.12、C++17、OpenMP、Embree 4 で検証。C++ には libembree-dev のヘッダーと libembree4.so.4 が必要。以下はこのフォルダで実行。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
sh compile.sh
python3 shoot.py east2 south2 plan lane1
```

work/pictures に出力する。全視点は引数なし。カメラ名は src/shots.py の SHOTS から選べる。付属の CPU 描画系は lamps の点灯位置と src/view.py の L を使う。煙は CPU では密度積分、一般のビューアでは透過面。

```python
from city import make
site = make("lane")
for x, y, heading in site["stand"]:
    print(x, y, site["ground"](x, y), heading)
```

## 書き出しと検査

生成済みの GLB を検査する場合は verify.py から始める。再生成時には同じ依存版を使用。timing.py は8本の再生成を含む。時間を測らない場合は python3 build.py でもよい。検査には最適化オプションを付けない。

```sh
python3 src/surface.py
python3 src/paving.py
python3 timing.py
python3 verify.py
python3 district_checks.py
python3 support.py
python3 contact.py
python3 exposure.py
npm install --no-save --no-package-lock gltf-validator@2.0.0-dev.3.10
node validate.cjs
```

基準版の再取得と比較には次を使う。作業中のファイルには上書きしない。lineage.py と compare.py は旧 GLB の SHA-256 を照合する。

```sh
old=d88fc9a5fecd446c19543ef89d48bc1b5bf49ef6
git fetch --depth 1 origin "$old"
mkdir -p work/base
git -C .. archive "$old" jerusalem-1c-v1 | tar -xf - -C work/base
python3 lineage.py work/base/jerusalem-1c-v1
python3 compare.py --baseline work/base/jerusalem-1c-v1
python3 compare.py
python3 pack.py
```

## 計測結果

| 対象 | 測り方と結果 | 表 |
|---|---|---|
| 街区 | 3,813戸を318街区に接続。1街区5〜20戸、共用境界5,382本、中庭1,484か所。屋上56種。壁で隣接する家と中心間25 m以内の同型は0組。隣の屋上との高低差の中央値1.84 m | blocks.csv、district.csv |
| 路地 | 各街区外周から最寄りの別街区までの距離2.234〜2.725 m。広場、交差点、城壁際と幹線の幅は別 | district.csv |
| 地面 | 1280×720の各画素に対する最初の交点を城壁内と宅地内に分類。露出した地表と道路を数え、屋上と神殿の床を除外。6視点の最大は城壁内9.23%、宅地内6.77% | coverage.csv |
| 南東からの坂 | south2 から道路中心を5 mごとに照射。120点中25点が見え、86点は家に隠れ、ほかは別の形に隠れる | route.csv |
| 戸と窓 | 同じ壁の開口端を測定。間隔は最小0.681 m。上階の戸と窓が接する例0。路地の石29,769個の見付け寸法は20.4〜48.7 cm | district.csv |
| 神殿と市 | 敷石の割付1.728×1.440 m、庭の人物432体。市は13台に5種ずつ。邸宅は柱頭の玉を除いて二段の石葉に変更 | district.csv、changes.csv |
| 接地 | 住宅、樹木、天幕、壺、人物などの支持位置と予約点計13,234点。該当の床三角形から上に0.25 mmを超えた点0。負数は地面側への沈み込み | support.csv |
| 面の重複 | 不透明な6,980,779三角形から、平面距離0.01 mm以内で内部が0.01 mmを超えて重なる対を抽出。該当0。辺の共有や煙を除く | audit.csv |
| 札と通路 | 6枚を読み込み、呼び出し、22点に身長1.70 mの人を置いたときの足裏差は最大7.32 mm。51視点の焦点と、門30 m、坂60 m、市95 mの歩行空間に合格 | standing.csv、focus.csv、walk.csv |
| 大きさと時間 | 8本の glTF 検証でエラー・警告とも0。生成から1280×720の最初の1枚まで17.61秒。速度は環境による | geometry.csv、measure.csv、timing.csv |

changes.csv は全形状をファイル名、メッシュ名、材質で突き合わせた表。版別の配置数、展開三角形数、全配置を包む東西・南北・高さの寸法を m で示す。same は頂点位置、三角形索引、全配置が同一。材質変更は削除と追加の組になる。面の微調整も changed になる。旧版の記録は baseline.csv。地形、門扉、谷の池、路地の路面などの一致を検査する。

[資料と仮定](資料.md) ・ [直し方](直し方.md) ・ [弱い所](弱い所.md)
