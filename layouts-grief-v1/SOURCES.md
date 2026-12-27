# 入力と条件

確認日 2026-12-27 UTC。カメラ、照明、物の倍率と置き方、比例寸法、影のための仮設物は独自設定（ours）。歴史上の特定の場所を測量した値ではない。以下の既存部品は権利者の利用許可を受け、確認用に読み込んだ。元の形や画像は配布物に含めない。今回の配置データと読み取りコードは [MIT](LICENSE)。

| source | 確認用に使った公開版と扱い |
|---|---|
| 人物の動作名と末尾の数字 | [robe-1c-v6](https://github.com/proofgauge/morphstage/tree/86ccac07b4f048a5a5e0c76da66a06301f09e190/robe-1c-v6) の動作名と0からのコマ番号。MIT。身長、座った時の位置、体表と長衣を利用。元の [GNM Body 4.0](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/LICENSE) は Apache-2.0。体表を軽量化し、色、向きと配置を変更 |
| 数字 | [household-v2](https://github.com/proofgauge/propmesh/tree/3246449f5a46a5837a1b1e1c2e9d44b4b097c24d/household-v2) の far の番号。01〜09は先頭に0。形を底中心に合わせて配置 |
| house、ground | [daily-places-v1](https://github.com/clarityframework/bible-props/tree/a604d0b22e2c479f9e8d336826f694c04a2ffa7e/daily-places-v1) の assets/judea/house.glb の Wall と Paving。壁の切り口、床の厚みと色を調整 |
| hills | [eden-v1](https://github.com/proofgauge/terramesh/tree/eb5bb83ff1e1b5bc2f8704ecc57bf778072cbd8c/eden-v1) の assets/furrows.glb から Surface を間引き、外の起伏に使用 |
| letter | [writing-v1](https://github.com/proofgauge/propmesh/tree/16e279bd42416f567bf3c9f1a78f60ba1e7a7bb8/assets) の同名の形。文字は転用せず紙と板の厚みを利用 |
| boulder、rock | [mountains-rocks-v1](https://github.com/clarityframework/bible-props/tree/4a052697a7a91cac43fb730f9502e52fd44b1ff4/mountains-rocks-v1) の assets/chalk/outcrop.glb と basalt/seat.glb。寸法と見る位置に応じて頂点を間引き、石の色を調整 |
| tree | [galilee-village-v1](https://github.com/clarityframework/bible-props/tree/a28851a386bbef535d52e62c0997b3ab0ff82d2a/galilee-village-v1) の models の hall（オリーブ）。形を分離して配置。樹高と間隔は独自設定 |
| sand | 地面は ground と同じ床板の外形を調整し、土色を当てた |
| cord、bar、block、shadow、plaster、curtain、flame | 個別の開口部に足りない吊りひも、桟、柱、戸枠、脇の塗壁、仕切り布、炎。箱と曲面から作った配置用の形 |
| grave | [journeys-v1](https://github.com/clarityframework/bible-props/tree/629783cd26d62947c6223e71b58172af1ffe20d1/journeys-v1) の spring.glb の grave。街道脇の墓の下端と位置を調整 |
| wheel | [holy-saturday-v1](https://github.com/clarityframework/bible-props/tree/dd0f76cfbb1460df959ec06b0cbb664193636f0c/holy-saturday-v1) の tomb.glb の Wheel。直径1.5 m、厚み0.3 m。面を南へ向けるため鉛直軸で−90度回した |
| flower、shroud | 独自に計算した花と波形の布。遠目の量感と寸法を合わせるための仮の面 |

## 観察した資料

各場面の references に所蔵番号、作品名、観察点を記録した。メトロポリタン美術館の [Open Access](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) で公開された CC0 画像。画像自体や作品の形は使わず、人物と背景の重なり、影と空きの配分を比較した。年代や場所の根拠には使っていない。

- [The Nile in front of the Theban Hills](https://www.metmuseum.org/art/collection/search/283148)
- [A Maid Asleep](https://www.metmuseum.org/art/collection/search/437878)
- [Principal Doorway of the Carthusian Monastery, Burgos](https://www.metmuseum.org/art/collection/search/283154)
- [Charity](https://www.metmuseum.org/art/collection/search/437422)
- [Camp with Ambulance](https://www.metmuseum.org/art/collection/search/12029)
- [Heart of the Andes](https://www.metmuseum.org/art/collection/search/10481)
- [Young Woman with a Lute](https://www.metmuseum.org/art/collection/search/437880)
- [The Annunciation](https://www.metmuseum.org/art/collection/search/437490)
- [The Oxbow](https://www.metmuseum.org/art/collection/search/10497)
- [Traveling Players](https://www.metmuseum.org/art/collection/search/437142)
- [The Third-Class Carriage](https://www.metmuseum.org/art/collection/search/436095)
- [Young Woman with a Water Pitcher](https://www.metmuseum.org/art/collection/search/437881)
- [An Artist Painting a Heraldic Shield in a Cabinet of Curiosities](https://www.metmuseum.org/art/collection/search/437139)
- [Dressing for the Carnival](https://www.metmuseum.org/art/collection/search/11116)
- [Northeaster](https://www.metmuseum.org/art/collection/search/11130)

[Yale Film Analysis](https://filmanalysis.yale.edu/cinematography/) の広角と望遠の見え方、[Adobe の三分割法の解説](https://www.adobe.com/creativecloud/photography/discover/rule-of-thirds.html) の視線と空白の取り方を参照。説明文は転載していない。

[Python](https://docs.python.org/3/license.html) は PSF。確認画像を作る時だけ、[NumPy](https://numpy.org/doc/stable/license.html) は修正BSD、[Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) は HPND、[Embree 4](https://github.com/RenderKit/embree/blob/master/LICENSE.txt) は Apache-2.0、[Noto CJK](https://github.com/notofonts/noto-cjk) は SIL OFL。道具は配布していない。
