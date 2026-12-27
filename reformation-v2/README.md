# 16世紀の室内・街路・印刷機

[比較帳をダウンロード](preview/reformation-v2.zip)して展開し、index.html を開いてください。最初の4枚に年代の説明はありません。下の見出しを開くと6項目の旧版と改訂版を10組、荷の近景を3枚、光を変えた4枚、印刷機の動きを見られます。画像はすべて 1920 × 1080。クリックで原寸表示できます。外部通信は不要です。

- 小部屋と書斎の開いた本は、左と右の各8面が側面につながり、表紙が天板に接します。講義台も同じ造りです。
- 川岸には8冊に麻布をかけた荷と麻ひもで縛った荷を置きました。後者だけを使うには parcel.glb を選びます。
- 手紙の外形は約11.91 × 8.02 cm。縦横に折り、赤い蝋の花印で留めました。封印具は回転体です。
- 本は紙の層、革のしぼ、角の色落ちを別々に作りました。書棚は3段、立てた57冊の高さ、厚み、角度、背の色を別々に設定しています。
- 市10軒と川岸7軒の間口は 4.13〜6.32 m。上階の張り出しは 30〜50 cm 以内。木部を赤く塗ったのは各1軒です。
- 講義板は FIAT LVX（創世記1章3節「光あれ」）。ラテン語の U を V と刻みました。

## 置き方

scenes/ 内の GLB は m 単位で上が +Y、カメラ側が +Z、右が +X。作図と grips.csv は右手系の Z 上向きで、glTF への変換は (x,z,−y) です。床と机に置く小道具の基準高さは0です。

|ファイルの幹|内容と使い方|
|---|---|
|shop と press|両方を同じ原点・拡大率1で重ねます。前者に作業場、乾燥中の紙、活字箱、後者に機械と版、インク玉があります。後者だけでも動きます|
|cell、lecture、tower、supper、gaol|小部屋、講義室、城の書斎、商家の食卓、牢。手前は撮影用に開けてあります|
|steps、market、wharf|掲示した木戸と石段、広場、布の荷に本を入れた川港。近景用の街路です|
|spectacles、glass、quill、candle、seal、letter|めがね、砂時計、羽根ペン、ろうそく、封の印、手紙。desk に1つずつ重ねられます|
|pocket、chain|小型の聖書と鎖付き大判聖書。机に置くとき鎖は +X に約0.85 m 空けます|
|desk、pages|単体用の机と英独2枚の校正紙。後者は机一体です。en.txt と de.txt に読みに対応する本文があります|

## 一度刷る

Impression を時刻0から再生し、回転と移動、紙のモーフを有効にします。終点を含む193キーです。単発用なので自動反復は切ります。grips.csv の frame は0始まり、座標は握り中央、またはつまむ位置の目安です。各行の target を選んで手の位置を拘束します。

|秒|操作|target|
|---|---|---|
|0〜1.30|インク玉で版にインクを付け、玉を台に戻す。紙押さえを閉じる|dauber-1、dauber1、frisket|
|1.03〜1.96|紙を張った枠を伏せる|tympan|
|2〜2.93|巻き胴を回し版台を0.96 m送る|rounce、bed|
|3〜3.91、4.11〜4.95|棒を引き、木ねじを回して圧板を約41 mm下げ、圧を抜く|bar|
|5〜5.94|版台を戻す|rounce、bed|
|6〜7.54|紙枠と紙押さえを順に開く|tympan、frisket|
|7.54〜8|刷った紙を端から持ち上げる|leaf|

## 部品から呼ぶ

このフォルダを作業場所として Python から次のように呼びます。札は cards/ 以下に21件。座標、size_m、視点は作図と同じ X・Y・Z 順です。向きは +X を0度、+Y を90度。lens は幅36 mmの撮像面に対する焦点距離 mm。ground は足元の床を調べる関数で、床のない点では例外になります。この年代に合う区分がないため world は省きました。

```python
from parts import part
room = part('tower')
print(room.path, room.size, room.ground(.58, -.84))
for name, material, vertices, triangles in room.meshes:
    print(name, material, len(triangles))
```

## 再生成

同梱の GLB は単体で読み込めます。再生成は Linux、Python 3.13、NumPy、Pillow、SciPy で確認。形式検査には Node.js、静止画の生成には C++17、OpenMP、Embree 4 のヘッダと libembree4.so.4 が必要です。次のコマンドはこのフォルダ内で実行します。モデルと札は上書きするので編集時には生成元のコードを保存してください。

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
npm install --no-save --no-package-lock gltf-validator@2.0.0-dev.3.10
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
mkdir -p textures
python src/surface.py
python src/typecase.py
python src/fibres.py
python build.py
python check.py
node validate.cjs
python parts.py
python test_cards.py
python audit.py
```

比較画像の再生成だけは旧版の scenes/ が必要です。下記の old は [旧版](https://github.com/clarityframework/bible-props/tree/8ed6a99a13a6a3b0be93fe40a9ec7f5c79f41e0f/reformation-v1) を work/old/ に展開した状態を指します。色と凹凸は各 GLB に埋め込んであります。

```sh
sh compile.sh
python src/plates.py work/before --before work/old
python src/plates.py work/after --aa 4 --ao 10
python src/plates.py work/extra room study teaching market-close --aa 4 --ao 10
python src/plates.py work/mode0 04a-book cargo-3 --light 0
python src/plates.py work/mode2 04a-book cargo-3 --light 2
python package.py work
```

preview/pull.mp4 は旧版の無音動画そのものです。8秒、24コマ毎秒、864 × 486。新しい背景での試写には python src/movie.py work/frames を使うと192枚の PNG ができます。比較用の動画は置き換えないでください。

## 検査結果

- [比較表](比較.md) に全ファイルのノード・三角形・外形と、家ごとの数値を載せました。旧版の9ファイルはバイト単位で一致。ほかのファイルを含め、同じ名前で位置と面が一致する部品は342件。動画、運動と手の表も旧版と一致しました。
- GLB は最大21,427,156バイト。形式検査は全21点でエラー・警告0。印刷機の全193キーで版台、加圧、紙をはがす動きと8か所の握りを確認。1コマの飛び0。
- 開いた本の葉と側面、138か所の支持を照合して浮き0。荷の布は中央の本への接触を確認。札から呼び出した26視点で壁への誤着弾0。身長1.70 mの関節模型を立位10点と着席3点に置き、靴底と床の差は最大0.934 mm。
- 4スレッドの CPU で標準の改訂版1枚に約5〜12秒。旧版と並べて表示し、本の小口、縫い端、結び目、封蝋、印の柄を2倍でも確認しました。

## まだ弱い所（影響の大きい順）

1. 初見の第三者2人による年代と異物の判定は未実施です。外から見える意匠は複数地域を参考にした一例で、町全体の復元ではありません。
2. 家は通りに向いた面が主です。裏や高い空撮では屋根の省略や奥行きの揃いが見えます。水面も範囲に限りがあります。
3. 荷の布は静止した形です。めくる、ほどく、手で押す動作には別の変形が必要です。支持の検査は対象を比較表に記載しました。全装飾の微小な隙間や布の内側の食い込みまで保証していません。単体の眼鏡は原点から約1 mm上にあるので机への配置時に1.04 mm下げます。

[資料と条件](資料.md) ・ [調整と追加](直し方.md)
