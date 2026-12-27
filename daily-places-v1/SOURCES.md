# 出どころと寸法

確認日 2026-12-27 UTC。画像、形、色、凹凸、光はすべてコードで生成。外部の画像や3Dデータは取り込んでいません。

|参照先|利用条件と範囲|
|---|---|
|[建築の道具](https://github.com/clarityframework/bible-props/tree/748adb7ade7efec0fe53b432157150d0d68728dc/builder-v1)、[石敷きの庭](https://github.com/clarityframework/bible-props/tree/2d1602e248d11419386497216188e38e1f7fcada/governor-court-1c-v1)|同じリポジトリの既存コード。mesh、portal、stone の壁・窓・柱、石の縁、GLB 書き出しと光線の追跡を引き継ぎ、塗膜、積み方、日射と灯火を変更|
|[暮らしの道具](https://github.com/proofgauge/propmesh/tree/c0aaeb7db381ee30e18893e13693533d1bccde97/household-v1) の [資料表](https://github.com/proofgauge/propmesh/blob/c0aaeb7db381ee30e18893e13693533d1bccde97/household-v1/手本.md)|指定の自作コードを移植。household 配下で形状を生成し、全体の単位に変換して配置。外部への再許諾の範囲を定めるものではありません|
|[Met 公開台帳](https://github.com/metmuseum/openaccess)、[CC0](https://github.com/metmuseum/openaccess/blob/master/LICENSE)|上記台帳由来の年代、所蔵番号、寸法を参照。[道具ごとの使用表](reports/period.csv) に元のページ、mm、登場回数を記録。写真は取り込んでいません|
|[上の町の住居跡](https://travelrova.co.il/language/en/the-priestly-homes-the-herodian-quarter/)、[古い通り](https://cityofdavid.org.il/en/the-pilgrimage-road/)|公開解説の参照。1世紀の町の石張りと住宅の比較。意匠や文の転載なし|
|[ポンペイの生活と美術](https://www.gutenberg.org/ebooks/42715)、[建築用道具の寸法表](https://github.com/clarityframework/bible-props/blob/748adb7ade7efec0fe53b432157150d0d68728dc/builder-v1/SOURCES.md)|前者は米国で公有。後者を通じて住宅と木戸、列柱庭、窓格子を比較。上階の窓 2.5 × 4 ft は比較値。今回の窓寸法は別途設定|
|[Baouît の調査](https://www.ifao.egnet.net/archeologie/baouit/)、[7世紀の室内資料](https://github.com/clarityframework/bible-props/blob/3c2035ed574aad1b4cf810d1ce3cada27e64e806/constantinople/cell/SOURCES.md)|資料中の焼成れんが、石灰塗り、木の書き物机の比較。エジプトなどの類例で、城内の特定の家の資料としてはいません。記述参照のみ|
|[比較に用いた公開作品](https://www.clevelandart.org/open-access) 1998.157、1996.10、1977.99、1990.120、1927.88、1927.123、1927.96|CC0 の所蔵画像で石壁、屋並み、日なたと陰を目視比較。後世の資料を年代の証拠には使わず、画素は転用していません|

## 制作寸法（ours）

台帳の長さ以外の全数値は設計値。壁 0.42 m、内側の表層 0.084 m、まぐさ 0.14 m、基本かかり 0.255 m。市場の検査通路 13.24 × 4.68 m、売台の高さ 0.84 m、宿の上階 3.153 m、食卓は 3.704 × 1.139 m、高さ 0.388 m。座る位置は横 1 m 間隔、前後 0.918 m。池はおよそ 3.2 × 2.53 m、柱の高さ 3.267 m、屋上の胸壁は上端約 0.72 m。縮尺検査用人形の身長 1.70 m。単体の検査片 portal.py に残る 16 インチの例は [米国で公有の建築概説](https://www.gutenberg.org/ebooks/14400) 。今回の壁厚には用いていません。

## 年代の扱い

- judea は1世紀後半、roman も範囲のうち1世紀後半を中心に設定。ローマの都市側は塗り腰壁、格子、寝台、瓦屋根を増やしました。
- east は7世紀前半を想定。れんがの帯、露出する積み方、低い敷物、木の灯台、7世紀型の灯を使います。都市の丸い屋根は遠景用の略形です。
- 使用表は美術館の年代幅と選択した時代が重なることを調べたものです。同じ地方に同じ物があった証拠ではありません。今回新たに設計した日よけ、天秤、荷車、家畜、つぼ、籠、食べ物、戸や家具、書字具、作業道具、印のない金貨などは比較用の単純な形。年代を確認できた実物に数えていません。
