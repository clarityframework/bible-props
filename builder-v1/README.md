# 古い町と建物を組み立てる

1棟ずつ中に入れる建物と、起伏に合わせた町を作ります。長さは m です。`assets` の8棟は色、法線、形が一つになった GLB です。Blender の glTF 2.0 読み込みとマテリアルプレビューで確認できます。地面と照明は別に用意してください。

## 初めの一棟

このフォルダで Python 3.12 か 3.13、NumPy と SciPy を使います。リポジトリの既存の実行環境も使えます。

```sh
python -m venv venv
. venv/bin/activate
python -m pip install numpy scipy
python build.py house --where jerusalem --when 30 --rooms 4 --rich .3 --age .5 --seed 8 out.glb
python audit.py --full
```

既存の出力は上書きしません。建物は奥が +Y、上が +Z、通りは手前、床面が 0 です。地下の基礎は負の高さです。GLB では右手系のまま座標を (X, Z, -Y) に変換し、単位を維持します。CSV は元の座標です。

| ファイル | 読み方 |
|---|---|
| `out.places.csv` | 家具と道具の候補位置、足元の中心、占有幅と奥行き、Z 軸回りの角度。家具自体は含めない |
| `out.openings.csv` | 単体の壁は along_y が真なら Y 方向に延び、centre は Y、axis は X。偽なら逆。sill と head は階の床からの高さ。sill が 0 の行は戸口 |
| `out.drains.csv` | 勾配の低い軒先など、排水の基準点 |
| `out.lots.csv` | 町だけに出る。区画番号、種、種類、部屋数、建物の原点、向き、外寸、豊かさ。町の開口表は区画番号と変換済みの座標、壁の方向を使う |

## 選び方

| 種類 | 指定できる語 |
|---|---|
| 住宅と宿 | `house` 石、土、れんが、中庭、ほら穴。`insula` 外階段と外廊下の貸し部屋。`inn` 中庭から上がる宿 |
| 大きな建物 | `synagogue` 壁沿いに石の長いすがある会堂、`palace` 広間、`temple` 外庭と列柱、`church` 身廊と半円の奥、`cloister` 回廊、`prison` 牢 |
| 道と境界 | `market` 屋根を掛けた通り、`fold` 羊囲い、`wall` 城壁、`gate` 門と左右の塔、`tower` 塔、`steps` 階段の道 |
| 水 | `aqueduct` 水道橋、`well` 井戸、`cistern` 貯水槽 |

`--where` は `jerusalem galilee bethlehem egypt rome babylon persia byzantium` のいずれか。ほら穴は `house --where bethlehem` です。`--when` は紀元前を負で指定します。年代は紀元前、紀元後400年未満、それ以降で石の割り付けを変える大まかな区分です。場所と年代の組み合わせが歴史上妥当かどうかは利用者が選びます。

`--rooms` は住宅と宿の合計1〜8室です。中庭と通路は数えません。`--rich` は0〜1で広さ、仕上げ、飾りを、`--age` は0〜1で角の減りを変えます。`--seed` は非負整数です。`--lod near` は寄りの面取りと葦の下地、`normal` は一棟用、`far` は街並み用です。遠景では一石ずつの面と細い木を省き、壁と屋根の支持面、開口を残します。

```sh
python build.py house --where bethlehem --rooms 1 --lod near cave.glb
python build.py palace --where babylon --when -570 --rich .85 court.glb
python build.py church --where byzantium --when 650 basilica.glb
python build.py insula --where rome --rooms 6 rent.glb
python build.py town --count 100 --where jerusalem --rich .41 --age .62 district.glb
python build.py examples rebuilt
```

町は遠景専用で1〜100棟です。道路に沿って建物ごとに向きを変え、敷地の四隅に合わせて基礎を作り、路面まで段を下ろします。高さを渡す時は `--heights ground.csv --pitch 10` を加えます。見出しなし、2行2列以上の長方形で、中心が原点、列が +X、行が +Y、各値は高さ m、pitch は格子の間隔 m です。外側では端の高さを保ちます。

## 見本と検査

`examples` の8棟は `buildings.py` の `EXAMPLES` から作ります。`village` と `courtyard` は石積みの小住宅と彩色した列柱のある家、`cave` は岩を背にした家、`tenement` は貸し部屋、`assembly` は会堂、`hall` は広間、`basilica` は教会、`gateway` は青い仕上げの門です。

- `checks.csv` に寸法と容量を記録。8棟の22開口で幅0.522 m、高さ1.70 m の通過範囲を三角形の外接箱で検査。階段では各段の中央の頭上も検査します。部屋の隅や曲がり角までの経路探索は行いません。
- glTF Validator 2.0.0-dev.3.10 のエラーと警告は各0件。Blender 4.3.2 で全8棟を読み込みました。
- `audit.py --full` は見本のバイナリ部分の再生成、18種類の既定形、8地域と3室数と3段階の住宅、宿と貸し部屋の全室数を検査します。標準の100棟は全区画の寸法の組が異なり、敷地同士の重なりは0件です。
- 別途、リポジトリの `check.py` で `chair` と `portal.py` の戸口試験片を各4設定で確認。指定の CAD 環境で戸口は各11部品、42,730、34,550、56,860、84,118三角形の順で全て合格しました。この CAD 検査の範囲は戸口単体です。

## 描画する場合

追加の描画環境は Linux、C++17、OpenMP、Embree 4 と Pillow です。Embree 4 の開発用ファイルを用意してから実行します。コードから外部サービスを呼び出すことはありません。

```sh
python -m pip install Pillow
make
OMP_NUM_THREADS=4 python view.py pictures
OMP_NUM_THREADS=4 python gallery.py pictures close
OMP_NUM_THREADS=4 python gallery.py pictures district
```

`-out` と `-in` は建物の外と中、`-detail` は寄り、`-scale` は寸法確認専用の青い身長1.70 m の人形です。人形や外景の植生は単体の GLB に含みません。`timing.csv` は1920×1080、画素あたり4本の視線、4スレッドでの計測です。各行の total_s は町の生成と描画準備、1枚の描画と JPEG 保存の合計です。

## 残る弱点

1. 町は曲がった道沿いでも街区の並びが規則的です。特に高い視点から見ると道路の間隔がそろって見えます。初見の人による年代や豊かさの判別は未検証です。
2. 場所ごとの骨組みや柱頭、ほら穴は代表的な特徴の組み合わせです。屋根の支持を含む構造計算、雨水の流体計算、遺跡の個別復元には使えません。
3. 近景ではしっくいの剝落や木口のささくれが控えめです。描画用の細かい粒は座標から計算し、GLB の表面は別途生成した凹凸画像を使うため差があります。

[寸法の出典と判断](SOURCES.md) と [直し方](直し方.md) を参照してください。
