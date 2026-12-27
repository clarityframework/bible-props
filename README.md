# Night car park

駐車場、5階の建物、4ドア車を共通の原点で組み立てる。すぐに使える3ファイルと、同じ形から描画・再出力するためのコードを収録した。

## そのまま使う

[敷地](assets/site.glb)・[建物](assets/building.glb)・[車](assets/car.glb) を同じシーンに glTF 2.0 形式で読み込む。位置を動かさず倍率1で合わせる。画像は内蔵している。[色と法線の画像](assets/maps/) は差し替え用の同じデータ。

- 単位は m。Blender に読み込んだ状態と Python では、車の前が +Y、右が +X、上が +Z。glTF 内部では (x, z, −y)。原点は手前の車の下。遠くの車は敷地の一部。
- 車は全長約4.51 m、全高約1.47 m。ミラーを含む幅は約2.19 m。`Door_L_front`、`Door_R_front`、`Door_L_back`、`Door_R_back` は前端を支点に独立して動く。Blender では XYZ オイラーの Z を、左なら −29°、右なら +29° にすると少し開く。0°で閉まる。`On_seat` は紙袋と上着をまとめた部品。
- [人を置く位置](assets/positions.csv) は足元または座面の中心。`clockwise_from_forward_deg` は +Y から時計回り。`seat_occupied` は荷物のある助手席なので、着席させる場合には荷物を移す。
- 灯具は敷地の `Area_1` から `Area_4`、ひさしとロビーの補助灯は建物の `Foyer_1` から `Foyer_4`。GLB は共通形状と標準材質、点灯中の光源を持つ。時間帯別の空、露出、ガラスの反射や結露の推移は付属レンダラーで計算する。汎用ビューアーでは背景や透明物の順序で見え方が変わる。

## 再生成する

Linux x86-64 と Python 3.12 で動作を確認した。GLB の生成・検査には Python の依存のみを使う。出力には新しいディレクトリ名を指定する。

```sh
git clone --depth 1 --branch delivery-night-carpark-v1 https://github.com/clarityframework/bible-props.git site-kit
cd site-kit
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1
python audit.py assets
python export.py work/set
python export.py work/car --only car --open 29 --fog 0.55
python audit.py work/set --output work/checks.csv
```

`--fog` は0が透明、1が最大。ガラスの内側に別の薄い面を置き、広がりを画像のアルファに変換する。`--open` は0〜62°。GLB 出力では4枚を同じ角度だけ外へ開く。個別の開き具合は各ドアのノードで変更できる。

## 絵を出す

描画には g++（C++17、OpenMP）、make、Embree 4 の開発パッケージ（Debian 13 の `libembree-dev` など）を追加する。動画を作るときは libx264 が使える FFmpeg も必要。まず小さい絵で確認し、最後に一括で出す。

```sh
make
export OMP_NUM_THREADS=4
python render.py work/draft --width 640 --aa 1 --view lot --hour 2340
python render.py work/inside --view glass --hour 0500 --fog 0.46 --video
python render.py work/side --view door --hour 0525 --open 24
python render.py work/full
python scale.py work/size.jpg
```

| 視点 | 内容 |
|---|---|
| `lot` | 駐車場と入口 |
| `backseat` | 後席から前方 |
| `glass` | 運転席から前の窓 |
| `door` | 左前の戸を開いた側面 |
| `above` | 車内から見上げる屋上と空 |
| `tyre`、`seat`、`pocket`、`canopy`、`leaves` | タイヤ、助手席、ドアの物入れ、ひさし、屋根の葉影 |

時間帯は `2340`、`0500`、`0525`。個別の描画で `--open` を指定すると運転席の戸だけが動く。一括では5視点を3時刻、近景5視点を夜に描く。`glass` の動画は透明から結露が広がる4秒間、24 fps、無音。`--fog` は静止画の値。`--width` は320以上かつ32の倍数。`--aa` は縦横それぞれのサンプル数で標準は3。`scale.py` は寸法確認用の人型だけを加える。

[検査表](assets/checks.csv) ・ [実測秒数](timing.csv) ・ [資料と実装範囲](SOURCES.md) ・ [直し方](直し方.md)

実測環境は Linux x86-64、CPU 4スレッド、1920×1080、1画素あたり9標本。一括描画は合計約421秒。窓の動画では静止した背景の描画後に、ガラスの表面座標を使って各コマの被覆率を計算する。秒数は同時実行の負荷を含む実測値で、機種によって変わる。
