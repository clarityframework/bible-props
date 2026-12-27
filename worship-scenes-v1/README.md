# 祈りと式の場　24例

preview/assembly.zip を展開し index.html を開く。通信不要。最初は場面名を隠し、二つの角度の絵だけを表示する。どちらの絵も押すと原寸で開く。「資料を見る」で配置図、順序、時代・伝統による違い、参照箇所に切り替わる。

| 種類 | ファイルの幹と内容 |
|---|---|
| 洗礼 | stream 川辺、basin 家の水槽、octagon 八角堂、font 現代の盤 |
| パンと杯 | supper 低い卓、homecup 家の食卓、altar 石の祭壇、plain 布を掛けた卓、todaycup 現代の卓 |
| 礼拝 | gather 起立、office 向かい合う時課、prayer ひざまずき、pews 着席 |
| 葬り | linen 岩棚、niche 地下墓、cloister 修道院の墓域、cemetery 墓地 |
| 結婚 | feast 婚宴、porch 戸口の誓い、vows 堂内での誓い |
| 朗読 | roll 会堂、refectory 食堂、pulpit 説教壇、family 家の食卓 |

## 配置を使う

models/ に1場面1ファイルのGLB。シーン0が通常、シーン1が20人の試験配置で、同じノードを共有する。片方ずつ読み込む。人のノードは P01 から P20、対応する腰掛けは S 番号。複数の材質があるときは同じ名前の全ノードをまとめて動かす。人のモデルには衣服を含む。葬りの布に身体は入っていない。静止した配置の例で、動作は順序のデータで渡す。

layouts/ の同名JSONに、各人の位置 base、向き yaw_deg、倍率 scale、姿勢 pose、手の構え action、役、女性・男性・子どもの区分、通常表示 default、座面、灯、順番 sequence を記録。objects.csv はGLBから読み戻した同名同材質のまとまりの外接範囲。plans/ の平面図は人物の向きと主要な道具を示し、灰色は増員用。catalog.psv と資料.md で史料と想像を区別した。

単位は m。上面図の右が＋X、上が＋Y、高さが＋Z。向きは＋Xから＋Yへ反時計回りに度。GLBでは (X,Z,−Y)。部品札は assembly-*.part.json。stand は通常の立位を差し替える場所、seat は座面。低い卓には手前に1か所空きを設けた。同じ位置に人物を二重に置かない。ground は設定した歩行面で、床目地と段差は検査時にGLBの三角形で照合する。札の時代分類は初期を bible、中世から近世を medieval、現代を modern にまとめた。正確な区分は各JSONの case.era を見る。

~~~python
from assembly import make
place = make("roll")
print(place["files"], place["sequence"])
print(place["stand"], place["seat"])
print(place["ground"](0, 0))
~~~

## 再現手順

配布済みGLBとZIPはそのまま使える。再計算は Debian 13、Python 3.12、C++17、OpenMP、Embree 4 のヘッダーと libembree4.so.4、Node.js の環境で実行した。このフォルダ内で次の順に実行する。

~~~sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
sh compile.sh
python src/surface.py
python build.py
python audit.py
python cards.py
python plans.py
npm install --no-save --ignore-scripts gltf-validator@2.0.0-dev.3.10
node validate.cjs
python shoot.py
python pack.py
~~~

1場面だけ描くならコンパイル後に python shoot.py roll を使う。画像は work/pictures に出る。--draft は work/small への試し描き。GLB単体では付属の光源・空・水面反射の見え方が異なる。札の lens は横36 mm換算。人物・道具に重ならないよう視点は通常人数を基準にした。

## 検査の範囲

- 24個のGLBで検証器のエラー、警告はともに0。各20人の実際の形から人物同士4,560組と各人物対建物・道具を照合し、三角形同士の交差は0。通常表示はこの部分集合。水に入るので水だけは固体の判定から分離した。collisions.csv にその数も記録。
- 札を読み、指定関数を呼び、181か所の立位と67か所の座面に1.70 mの検査用人物を置いた。supports.csv の足の差は最大3.99 mm以内。cast_check.csv は全480人について別に測定。視点は48か所。中央の最初の面が当該人物または祭具などで、壁や天井に当たらないことを sight.csv に記録。
- 初見での判別には展開後そのまま24問に答える。順番は無作為。各問で六分類または「分からない」を選ぶ。一覧・採点・CSV保存は最後に出る。保存した回答は外へ送らない。1世紀の食事と現代の配餐などは同分類。礼拝中に着席して聞く例と朗読が主題の例は、視点の違いで判断が分かれうる。

## 弱い所（大きい順）

1. 初見の第三者の正答率、各伝統の当事者の受け止めは未測定。顔、服、手は同じ細かさにそろえ、個人の特徴を誇張していない。
2. 3世紀の小室には増員用の広い前室を設けた。位置、人数、服の配色、手の高さなどは想像を含む。家族の場所や特定の地域の慣習を他の教会へ一般化しない。
3. 検査は静止時の表面交差を対象とした。移動中、同じ人物の袖と胴などの内部、完全に内包された物は対象外。本の線は判読用の文字ではない。
