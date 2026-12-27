# 資料と扱い

参照日は 2026-12-27 UTC。複数の地域の特徴から作った類型で、特定の建築の実測復元ではありません。組積、文様、文字の線、枝葉、細かい表面、光は数式と乱数から生成しました。外部の写真、スキャン、書体、音、生成画像、テクスチャ、3D データは収録していません。

| 対象 | 資料 | 参照した点・条件 |
|---|---|---|
| 造形の基盤 | 同リポジトリの [builder-v1](https://github.com/clarityframework/bible-props/tree/748adb7ade7efec0fe53b432157150d0d68728dc/builder-v1) | 内部の既存コード。Site、mesh、石積み、門の試験片、GLB、光線計算、比較人形を複製して拡張。比較用に delivery-constantinople-7c-v1 の石・光も目視した。 |
| 初期の石造と後の構法 | [円形アーチ](https://www.metmuseum.org/essays/romanesque-art)、[尖頭アーチ](https://www.metmuseum.org/essays/gothic-art)、[大聖堂](https://whc.unesco.org/en/list/81/) | 厚壁と開口、リブ、外側の支え、1194年以降の再建と13世紀のガラス。記述だけを参照、権利留保の画像は使用しない。 |
| 色ガラスと写本 | [中世のガラス](https://www.metmuseum.org/essays/stained-glass-in-medieval-europe)、[本の構造](https://www.metmuseum.org/essays/the-art-of-the-book-in-the-middle-ages) | 鉛桟と色片、支持板と頁。一般的技法を参照。光、葡萄、鳥の構図と字形は新たに設計。 |
| 修道院 | [西欧の修道生活](https://www.metmuseum.org/essays/monasticism-in-western-medieval-europe)、[修道院遺構](https://www.english-heritage.org.uk/visit/places/rievaulx-abbey/history-and-stories/) | 集団生活、回廊と諸室との関係。本文の事実のみ。 |
| 商家と農家 | [1290年頃の商家](https://www.english-heritage.org.uk/visit/places/medieval-merchants-house/)、[木造農家](https://www.wealddown.co.uk/buildings/bayleaf-farmstead/) | 店と生活の場、木架構と炉。農家の例は後代。13世紀の実測根拠には使っていない。 |
| 建設 | [復元工事の現場](https://www.guedelon.fr/en) | 13世紀の工法と作業場の参考。木の車、吊り具と石工小屋は設計案。 |
| ラテン語 | [創世記1章3節](https://vulgate.org/ot/genesis_1.htm)、[福音書1章1節](https://vulgate.org/nt/gospel/john_1.htm)、[8章12節](https://vulgate.org/nt/gospel/john_8.htm)、[20章19節](https://vulgate.org/nt/gospel/john_20.htm) | 古代の公有本文の短い抜粋だけを照合。現代語訳・組版は未使用。FIAT LVX、IN PRINCIPIO ERAT VERBVM ET VERBVM ERAT APVD DEVM、EGO SVM LVX MVNDI、PAX VOBIS。大文字で U は V と表記。 |
| 絵との比較 | [公開作品の検索](https://openaccess-api.clevelandart.org/api/artworks/)、[オープンアクセス](https://www.clevelandart.org/open-access) | APIの share_license_status が CC0 と示すものだけを比較表示。下記は作品の所蔵番号。絵から画素や形を転用していない。 |

| 観察 | 所蔵番号 |
|---|---|
| 回廊の奥行きと修道院の輪郭 | 1981.14、1996.337、1975.37、2005.199、1991.233 |
| 身廊の明暗と石橋の水際 | 1940.560、1971.1、1987.130 |
| 道の幅と軒の重なり | 2008.356、1929.552、1966.177、1977.122 |

## 寸法の根拠

表中の資料で寸法を確定できる同一の建物はありません。1.70 m は照合用の指定身長です。下表とコードの制作寸法、材料色、カメラ、年の境界、配置は全て **ours**。既存の portal.py の 0.4064 m だけは同ファイルにある別例の16インチで、今回の教会壁の根拠には使いません。

| 部分 | ours、単位 m |
|---|---|
| 円形アーチの身廊 | 柱芯間 7.098、柱間 4.713 × 4、ヴォールトの迫元 8.115 |
| 尖頭アーチの身廊 | 柱芯間 7.720、柱間 5.419 × 4、迫元 12.510 |
| 回廊 | 庭辺 12、柱間 3、迫元 2.211 |
| 踏み車 | 外側の輪の半径 1.744、左右の輪の間隔 0.982 |
| 橋 | 3連、径間 5.738、壁芯間 5.622 |
| 戸、段、腰掛け | 戸の最小幅 1.046、蹴上げ 0.154、踏面 0.341、座面高 0.44 |
