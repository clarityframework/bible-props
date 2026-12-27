# 造形の根拠と利用条件

地名は地域と年代の目安。各棟と周囲の配置は独自に構成した。壁画、モザイク、衣装の線、文字の輪郭、材質、空、建物、小物は数式とコードによる作画。外部の画像、フォント、3Dデータ、本文の転記は含まない。

|対象|参照した情報と条件|反映箇所と推定の範囲|
|---|---|---|
|地下墓所|[地下の通廊と壁龕](https://en.wikipedia.org/wiki/Catacombs_of_Rome)、[初期の図像](https://en.wikipedia.org/wiki/Early_Christian_art_and_architecture)。公開解説で構造と主題を確認|2～4世紀。掘削した凝灰岩、積み重ねた横長の墓、石のふた、家族墓室。地上の門と墓域、通廊の間隔、絵の組み合わせは推定|
|壁画|同じ図像資料と[いかりと十字の区別](https://en.wikipedia.org/wiki/Crux_gemmata)。図像の題材のみ|肩に羊を担ぐ牧者、いかり、魚、海に投げ出された人物と大魚の4題。原画は [src/art.py](src/art.py) に記述した独自の線と顔料層|
|シリアの改築住宅|[ドゥラ・エウロポスの建物と各室の寸法](https://en.wikipedia.org/wiki/Dura-Europos_church)。数値と部屋の機能を参照|3世紀半ば。広間の内法約12.9×5.15m、天井約5.07m、中庭の一辺約7.7m、洗礼室約6.8×3.15m、水槽内幅1.63m、底から縁まで約0.95m。柱2本、星の天井、覆いのある槽。通路を平らにし、付属室と方位を一部整理。壁画の配置と家具は推定|
|会堂|[身廊・側廊・高窓と裁判の施設](https://en.wikipedia.org/wiki/Basilica)。構成のみ|4世紀末。平らな梁に木の小屋組、採光用の高窓、丸い後陣。寸法と配色は独自|
|十字の年代|[図像の出現時期](https://en.wikipedia.org/wiki/Christian_cross)、[宝石の十字と末広がりの腕](https://en.wikipedia.org/wiki/Crux_gemmata)。後者は4世紀末の石棺断片の例を記す|2～3世紀の場では動物やいかりを用いた。会堂の小円内にのみ、先端が広がる等腕の十字を配置。人物を付けていない。石棺の意匠をモザイクに置くのは表現上の推定|
|ラテン語|[創世記1章3節](https://www.vatican.va/archive/bible/nova_vulgata/documents/nova-vulgata_vt_genesis_lt.html)。古くからの短句を校合。現代版全体や画像を使用しない|「Fiat lux」（光あれ）。碑文風に U を V で表し FIAT LVX とした。ここにこの銘があったという主張はしない|
|都市住宅|[ローマの邸宅](https://en.wikipedia.org/wiki/Domus)。空間の配置を参照|周柱式の庭、水盤、書見室。後期古代を想定した家具。特定の住居や蔵書に対応しない。開いた冊子の筆跡は短い線で表した記号|
|公的施設|上記の裁判施設と[円形競技場の構成](https://en.wikipedia.org/wiki/Colosseum)。構造の用例のみ|1～4世紀を想定。高座と柵、採光窓のある牢、アーチの反復と周回通路。競技場は小規模の円形に置き換えた。三棟の位置関係も独自|
|荒れ野|[エジプトの独居房](https://en.wikipedia.org/wiki/Kellia)。年代、土れんがと生活単位を参照|4～5世紀。独居房と自然の洞窟を離して配置。小屋は木と葦の平屋根とした。遺跡に残るれんが造りのヴォールトや集落の実測復元は行っていない|

公開解説は事実の照合に限った。百科事典本文には各記事の記載条件があり、ここに転載した本文や画像はない。

## 画面の見比べに用いた作品

画像を入手する前に美術館の公開APIで各作品の `share_license_status` が `CC0` のものを選んだ。外部作品は比較専用。作画の入力や同梱物には使っていない。

|所蔵先と登録番号|利用条件|見た箇所|
|---|---|---|
|[クリーブランド美術館 1922.225](https://www.clevelandart.org/art/1922.225)、[1943.601](https://www.clevelandart.org/art/1943.601)、[2022.93](https://www.clevelandart.org/art/2022.93)|[CC0](https://creativecommons.org/publicdomain/zero/1.0/)|円形の壁の回り込み、アーチの陰と縁の厚さ|
|[1971.1](https://www.clevelandart.org/art/1971.1)、[1940.560](https://www.clevelandart.org/art/1940.560)、[1981.14](https://www.clevelandart.org/art/1981.14)|CC0|柱の重なり、高い窓からの明るさと床の影。年代の異なる作品を構図に限って参照|

## 実装

|手段|利用条件・用途|
|---|---|
|Python、NumPy、SciPy、Pillow|PSF、BSD、BSD、HPND系。形状、数値計算とJPEGの入出力|
|[Embree 4](https://www.embree.org/)|Apache-2.0。CPUでの可視性と影の検査|
|[glTF Validator](https://github.com/KhronosGroup/glTF-Validator)|Apache-2.0。書き出し後の検査|

外部ライブラリは利用者の環境で導入する。部品に外部バイナリを同梱していない。
