# 都と谷　紀元30年ごろのエルサレム

preview/city.zip を展開して index.html を開く。最初の6地点は同じ構図で5種類の光を切り替えられる。左右の矢印で場所を移り、絵を選ぶと原寸で開く。通信不要。計45地点69枚。ファイル名・視点・画角・時間帯の索引は views.csv。

## 立体を使う

models の8つのGLBを倍率1、移動と回転なしで読み込む。単位は m。各ファイルは既に同じ座標にある。既存の外構と内庭を使っている場合は下の2つを重ねて入れない。以前の遠景を無効にする。

| ファイルの幹 | 内容 |
|---|---|
| hills | 地形と城壁、西の砦、橋、オリーブ畑、遠い家 |
| precinct、courts | 既存と一致する神殿の外構と内庭 |
| ascent | 600 mの段道、市、南の池 |
| lane、court | 下の町の路地と外階段、上の町の邸宅。末尾の s の有無に注意 |
| gate、camp | 北の城門と天幕、つなぎ場、炊事の煙 |

制作・札の座標は東X、北Y、上Z。GLBの値にするには (X,Z,−Y)。灯は lamps/*.json。昼は照明ベクトルを札に記録した。明け方・夕方・暗天・満月の色と向きは src/view.py の L を使う。GLBは形と材質を持ち、空と照明は別に設定する。煙は一般ビューアで透過面、付属のCPU描画で密度積分になる。

## 再現手順

Debian 13 x86-64、Python 3.12、C++17、OpenMP、Embree 4（libembree-dev のヘッダーと libembree4.so.4）、Node.js を使用。以下はこのフォルダで実行。配布済みの形で試すなら最初の5行と python shoot.py east1 だけでよい。

~~~sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
sh compile.sh
python shoot.py east1
python src/surface.py
python timing.py
python verify.py
npm install --no-save --ignore-scripts gltf-validator@2.0.0-dev.3.10
node validate.cjs
python shoot.py
python pack.py
~~~

timing.py は build.py 全体の再出力も行う。再生成は固定の乱数と同じ依存版を用いる。単にGLBと灯を作る場合は python build.py。画像は work/pictures に出る。python shoot.py gate1 near6 のように視点名を並べられる。pack.py は全景の生成後に実行する。

~~~python
from city import make
place = make("lane")
x, y, yaw_deg = place["stand"][0]
z = place["ground"](x, y)
print(place["files"], x, y, z, yaw_deg)
~~~

札は city、ascent、lane、court、gate、camp の6枚。make は毎回周囲を含め全体を組み、指定した場所の情報を返す。立つ位置の角度は東を0度、北を90度。ground は歩ける床の推定高から上下の範囲を限って実際の三角形を探す。指定地点付近向け。専用の着席点なし。lens は横幅36 mmの撮像面換算。札の look は同じ向きで手前の表面までに収まるようにした。

## 実測

- geometry.csv と measure.csv に書き出した形から測った結果を保存。8ファイル中最大15.45 MB、検証器のエラー・警告は全て0。遠景は56種、2,263戸、1戸最大660三角形。軸、間口、階数、付属屋と向きを変えた。丘の2ファイルは元のSHA-256と一致。
- timing.csv はCPU4コア相当の実時間。既製の表面を使い形の生成・出力3.92秒、組み立て3.04秒、東1の1280×720の描画・保存1.61秒、計8.57秒。環境準備・コンパイル・表面の生成を除く。全画像の個別時間は1枚最大3.34秒以内。5種類の光を変える時も、初回の面情報の計算時間を各枚に加えた。
- verify.py は札を読み直して呼び出す。22点で身長1.70 m、左右の足中心間19.6 cm、周囲30 cmを検査。足中心と床の差は最大7.32 mm。45視点で視線の中央が焦点より手前に遮られないことを検査。standing.csv と focus.csv を参照。4900は遮蔽物がない場合の探索限界。
- walk.csv は門30 m、坂60 m、市の道95 mで幅60 cmの帯を縦横5 cm刻みで検査した。48,139点、基準面とのずれは最大7 mm。上方の空きは最小2.47 m超。市の道では段ごとに足元を変えている。

## 残る弱点（大きい順）

1. 第二城壁は推定経路で、池の位置には南に約26 mの差がある。階段道の舗装年代と蹴上げにも仮定がある。資料.md を参照。
2. 近くで使う街路の外には簡略家屋があり、隣棟や地面との食い込み、付属屋の似た輪郭が残りうる。全戸の内部と全市を歩くための連続した経路はない。
3. 羊と人は大きさと配置を示す簡略形。満月の向き、煙の流れや空の色は設定値。実際の特定の日の天文現象は再現していない。
