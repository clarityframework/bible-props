# 出どころと制作判断

美術館の公開条件と作品レコードを照合し、画像は既存版や今回の絵との目視比較に限定しました。掲載する三角形、色材、表面の模様、文字、絵はすべてコードから生成しました。外部の写真、フォント、スキャン、生成画像、素材集は含みません。

| 資料 | 利用条件と参照した点 |
|---|---|
| [旧版とその資料表](https://github.com/clarityframework/bible-props/tree/588ba83075f9c8d352d9232f481d8f0d2910acf0/medieval-v1) | 同一リポジトリの既存部品。石積み、建築、屋外、小道具、光線計算、出力、検査を継承し、変更前の画像と GLB を比較に使用。旧版が参照した建築史資料はリンク先の SOURCES.md に記載 |
| [市街の検査](https://github.com/clarityframework/bible-props/tree/delivery-jerusalem-1c-v2/jerusalem-1c-v2) と [画像比較](https://github.com/clarityframework/bible-props/tree/delivery-journeys-v2/journeys-v2) | 同一リポジトリの三角形の分離判定とオフライン比較画面を応用 |
| [クリーブランド美術館の公開条件](https://www.clevelandart.org/open-access) | 作品データの share_license_status が CC0 のものを参照 |
| [1952.88](https://www.clevelandart.org/art/1952.88)、[1968.190](https://www.clevelandart.org/art/1968.190)、[2011.52](https://www.clevelandart.org/art/2011.52) | 1030年頃の装飾頭文字、1100年頃のラテン語聖書の挿絵、1225–50年頃の聖書断葉。頭文字の大きさ、本文の密度と彩色の比較 |
| [1948.147](https://www.clevelandart.org/art/1948.147) | 1779年の野菜市。山の崩れ方と前後の重なりのみを参照。中世の品種や売り方の根拠にはしていない |
| [メトロポリタン美術館の公開条件](https://www.metmuseum.org/hubs/open-access) | 公開 API で isPublicDomain が true の収蔵品のオープンアクセス画像を CC0 として目視参照 |
| [466368](https://www.metmuseum.org/art/collection/search/466368)、[470314](https://www.metmuseum.org/art/collection/search/470314)、[471179](https://www.metmuseum.org/art/collection/search/471179)、[283081](https://www.metmuseum.org/art/collection/search/283081) | 13世紀の詩編の断葉、1130–40年頃の回廊、12世紀の集会室、1858年に撮影された大聖堂の内部。文字の濃淡、柱列とアーチ、目地の浅い陰、窓と石の明暗差を比較 |
| [創世記 第1章](https://vulgate.org/ot/genesis_1.htm) | 古代の公有ラテン語本文の1–11節を照合。左頁1–7節、右頁8–11節。genesis.txt は1行1節。句読点、改行、大文字、長い s、彩色は独自の組版。現代の翻訳やページの意匠は使用していない |

## 制作上決めたこと

- 修道院の平面と方位、戸口、煙出し、草木、家具、寸法、色、年を切り替える境界は演出用の設計値。特定の村や修道院の実測値ではありません。
- 市の品目をりんご、洋なし、たまねぎ、かぶ、キャベツ、豆に、花壇をセージ、ラベンダー、ういきょう、ねぎに絞りました。作物の配置、熟度、季節が同時にそろう設定は制作判断です。
- 文字の線や飾りは筆先の傾きと自作の筆順で描きました。写本の年代ごとの違いを見せるため、片段20行にそろえました。特定の写本の書体の転写や、聖書の特定の版面の復元は行っていません。
