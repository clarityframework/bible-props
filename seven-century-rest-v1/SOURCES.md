# 材料と時代の照合

全ての形状、色、布の織り、法線、光、水面を数式とメッシュで作成した。画像・写真・既存の立体・地形データを部品には使っていない。目視比較と年代の根拠を分けて記す。

## 時代別の確認

|場所|参照した記述と年代|反映した物と推定範囲|
|---|---|---|
|皇帝の部屋|[宮殿のモザイクの出土](https://en.wikipedia.org/wiki/Great_Palace_Mosaic_Museum)、[6世紀の色石と柱の比較例](https://www.thebyzantinelegacy.com/sergius-bacchus)、[封印の材料](https://en.wikipedia.org/wiki/Bulla_%28seal%29)|7世紀。色石の小柱、モザイクの床、ひもを通した鉛の封。部屋の用途と寸法、窓の列、紫の幕の位置、背もたれの十字、花の模様と印の意匠は想像。印に文字や人像は付けていない。|
|筆記・灯|[葦ペン 580～640年](https://www.metmuseum.org/art/collection/search/474923)、[7世紀の土製油灯](https://www.metmuseum.org/art/collection/search/241680)、[7世紀のインクとパピルス](https://www.metmuseum.org/art/collection/search/474678)|7世紀。葦の軸、墨、折った文書、芯のある土器。比較地点が異なる。文書の大きさ、ペンの長さ、器の口と灯台は想像。土器のひも状の取っ手と表面の凹凸を生成した。|
|牢と廊下|[石とれんがを併用した市壁](https://en.wikipedia.org/wiki/Walls_of_Constantinople)、[しっくいと石灰岩の比較地](https://www.ifao.egnet.net/archeologie/baouit/)|7世紀。高窓、鉄格子、木戸ののぞき口、土の床、石敷き、寝わら、腰掛け、鎖。特定の牢を示す資料はなく、牢の設備と位置は想像。奥の壁で廊下を閉じた。|
|陸門と海門|[5世紀からの陸壁・海壁と門](https://en.wikipedia.org/wiki/Walls_of_Constantinople)|7世紀。石積みの間にれんがを帯状に置いた。門の外の道と、陸門の内側の次の防壁を区別。帯の段数、塔の間隔、門の形、櫓の高さ、桟橋の場所は想像。地震後の改築や後世の門をそのまま移したものではない。|
|船と荷|[東地中海の船と交易](https://en.wikipedia.org/wiki/Yassi_Ada)|7世紀。板を継ぐ船体、帆柱、畳んだ帆、綱、素焼きの容器。船は全長約6.5mの小舟として設計した。発掘船の寸法、帆装、積荷の復元はしていない。具体的な構造は想像。|
|とりで|[ラジカの歴史](https://en.wikipedia.org/wiki/Lazica)、[6世紀に使われた丘上の要塞](https://en.wikipedia.org/wiki/Nokalakevi)|7世紀中頃、黒海東岸側を想定。急斜面に守られる石の防備を参考にした。662年の特定の塔との同定はしていない。二塔、胸壁、谷の形、植生、霧と雪は想像。|
|家の戸口|上記の7世紀の油灯としっくいの比較例|7世紀。木戸、土壁の塗り、焼き物、低い梁。窓と戸の向き、夕方の光と家の寸法は想像。|
|二階|[1世紀の石造住居](https://en.wikipedia.org/wiki/Herodian_Quarter)、[住居内の遺物](https://en.wikipedia.org/wiki/Burnt_House)|1世紀。階のある住宅、しっくい、木梁、土器、油灯。木戸を閉じ、13席の卓を設けた。建物の上部、家具、席数、階段は想像。簡略形の灯を共用。7世紀の室内装飾、儀礼椅子、封印は置いていない。|

この表で時代の矛盾を特定した物は0件。想像とした箇所には、実在や年代を確定できない物も含む。設備の全てが両地域で発掘されたという意味はない。資料の文章は事実確認に限り、文章の転載、画像や図面の取り込みはしていない。百科事典の本文は各ページに記載された [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) などの条件、その他の解説は各機関の条件による。

## 目視の比較とコード

|出どころ|照合箇所と使用条件|
|---|---|
|クリーブランド美術館の [1930.23](https://www.clevelandart.org/art/1930.23)、[1940.813](https://www.clevelandart.org/art/1940.813)|宮殿の明暗、戸の奥行き。|
|同館の [1941.26.7](https://www.clevelandart.org/art/1941.26.7)、[1941.26.1](https://www.clevelandart.org/art/1941.26.1)|厚い壁と低い位置から見る格子の明暗。|
|同館の [2022.58.24](https://www.clevelandart.org/art/2022.58.24)、[1985.35](https://www.clevelandart.org/art/1985.35)、[1917.1335](https://www.clevelandart.org/art/1917.1335)、[1943.559](https://www.clevelandart.org/art/1943.559)|崖と塔の輪郭、遠い山の濃淡、帆柱と綱。いずれも年代や実在の根拠には使っていない。|
|上記の目視比較8点|取得前に美術館の公開APIの各レコードで `share_license_status = CC0` を確認した。[公開条件](https://www.clevelandart.org/open-access)。画像は同梱していない。|
|[建築生成の基礎コード](https://github.com/clarityframework/bible-props/tree/cb35489610be566cfc24647ad07652d7e9ab9f9a/early-church-v1)、[同じ縮尺の比較例](https://github.com/clarityframework/bible-props/tree/3c2035ed574aad1b4cf810d1ce3cada27e64e806/constantinople)|このリポジトリで作成したメッシュ・表面・読込・照明・検査コードを複製して改修した。後者は縮尺と光の比較のみ。配布条件は元リポジトリの取り扱いに従い、別途第三者への利用許諾を付けていない。|
