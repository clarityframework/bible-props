# 石と土の建築　東方とアフリカ

展開した `preview/east.zip` の中の `index.html` を開く。通信不要。末尾の「全12か所の図譜」で外観、灯火、遠景、細部、衣装の順に閲覧できる。画像は1136×639、各5枚、計60枚。クリックで原寸表示。モデルとソースは同じ配布元の east-africa-church-v1 フォルダにある。

## 地名を隠した見分け方

初見の人に図譜や資料を先に見せず、上の外観6枚に対応する遠景を1枚ずつ選んでもらう。上下は別々に並べ替わる。迷えば「不明」も選べる。全6組を照合し、全て一致したかを記録する。画面内だけで集計し、送信や保存はしない。題材は次の表の各行から1か所ずつ。地名を知っているかは問わない。

|地域|ファイルの頭|画面で探す所|
|---|---|---|
|シリア|arc、column|双塔の間の深いアーチ。独房から柱を見上げる小さな囲い|
|エジプト|red、white、bank|赤煉瓦の内陣に二段の壁龕。白い堂の長い列柱。岸辺の家と帆|
|エチオピア|field、cross|四方に窓形を刻んだ石柱。地表より低い三重十字の屋根|
|アルメニア|cone|赤瓦の尖塔、外に立つ組紐と十字の石|
|ペルシアから中国|gulf、oasis、tablet|中庭と僧室、土の城壁と天幕、亀座の碑と堂|
|ヌビア|river|川近くの石と煉瓦の堂。北側廊の壁画と頭巾|

## 取り込む

`models/` の GLB は自己完結した静止モデル。建物・地形に服の見本を配置済み。名前が man または woman で始まるノードが衣装用。単体は `arc-man.glb` など。正面は −Y。柱上の修道者は Ascetic。縮尺は m。太陽・空気・点光源は描画側で加える。GLB だけを表示する場合は glTF 2.0 の頂点色と法線マップを有効にし、照明を加える。

札の module と call は次のように使う。モデルのパスを返すだけなら Python 標準ライブラリで足りる。

```python
import parts
print(parts.part('river'))
print(parts.part('river-woman'))
print(parts.river_ground(1.28, 1.817))  # NumPy 使用
```

札と Python は Z が上。X 正方向を方位角0度とし、Y 正方向へ回す。GLB は (x,z,−y) の Y 上。建物の奥はおおむね +Y。地理上の東を奥にした堂もある。独立した敷地ごとに原点を置く。size_m は遠景と地形も含む外接箱。建物寸法は資料と dimensions.csv を使う。ground は地表と基壇床の上面を返す。壁や調度を避ける配置は stand で確認した点に限る。

画角は幅36mm基準。照明の sun は物から光源へ向かう単位方向で先頭の絵の値。カメラ原値は cameras、灯心は lamps、立ち位置は positions。照明番号0は朝、1は日中、2は夕、3は灯。札の day には朝も含む。world は便宜上4～9世紀を 7c、11世紀以降を medieval にまとめた。実際の想定年を資料.mdに記した。

## 作り直す

Linux x86-64、Python 3.12、g++ と OpenMP、Embree 4 のヘッダと libembree4.so.4、Node.js と npm を使用。このフォルダで実行する。embree4 が標準外の場所にある場合は親の include ディレクトリを CPLUS_INCLUDE_PATH に設定する。環境構築済みなら外部通信は不要。

```sh
python3 -m venv work/venv
. work/venv/bin/activate
python -m pip install -r requirements.txt
npm install --no-save --ignore-scripts gltf-validator@2.0.0-dev.3.10
export PYTHONPATH=.:src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
python src/surface.py
python src/paint.py
python build.py
sh compile.sh
python verify.py --cards
python verify.py
node validate.cjs >validation.txt
python shoot.py 1136
python pack.py
```

## 照合

- validation.txt はモデル名、エラー、警告、情報の順。36個でエラー・警告とも0。最大21,043,024バイト。sizes.csv に個別の値がある。
- dimensions.csv で27寸法を読んだ。設計値との差は最大0.042 mm。資料が不明な寸法も設計と一致するか検査している。史実との区別は資料.mdにある。
- verify.py は全札の呼び出しで GLB を読み、34点に身長1.700 mの検査用人型を置く。靴底と半径0.30 mの周囲を調べ、足元の差は0.001 mm未満、頭上までの空きは最小2.67 m以上。soles.csv の4900以上は射程内に天井なし。椅子の指定はない。
- 全84画角で中心と周囲8方向を測った。中心の注視点より手前に壁がある場合、または9本の中で最短の距離が0.5 m未満か注視距離の57%未満なら失敗する。views.csv に結果を保存。原画の画角と方向の一致も調べる。
- 岩壁や塀が服を隠した構図を直し、川の遠岸の起伏を下げ、柱の側面に窓形を刻み、碑文を拡大して字画を調整した。

## 残る弱点（大きい順）

1. 6地域の初見照合は実際の第三者から回答を得ていない。上から見た紅白二院とヌビアの方形平面は紛らわしい。照合用の組には赤い院とヌビアを両方含めた。
2. 一部の建物は基準寸法が限られる。塔の上部、広域地形、衣装、堂内の細部には想像が多い。後代の増築は資料で識別できたものを除いた。
3. 碑は題と本文冒頭の抜粋。筆跡と旧字の細部には省略がある。壁画は主題からの描き起こし。人物は衣装用の簡略な顔・手で関節や動きはない。
