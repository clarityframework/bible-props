# 入力と条件

確認日 2026-12-27 UTC。カメラ、照明、物の倍率と置き方、比例寸法、影のための仮設物は独自設定（ours）。歴史上の特定の場所を測量した値ではない。以下の既存部品は権利者の利用許可を受け、確認用に読み込んだ。元の形や画像は配布物に含めない。今回の配置データと読み取りコードは [MIT](LICENSE)。

| source | 確認用に使った公開版と扱い |
|---|---|
| 人物の動作名と末尾の数字 | [robe-1c-v6](https://github.com/proofgauge/morphstage/tree/86ccac07b4f048a5a5e0c76da66a06301f09e190/robe-1c-v6) の動作名と0からのコマ番号。MIT。身長、座った時の位置、体表と長衣を利用。元の [GNM Body 4.0](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/LICENSE) は Apache-2.0。体表を軽量化し、色、向きと配置を変更 |
| 数字 | [household-v2](https://github.com/proofgauge/propmesh/tree/3246449f5a46a5837a1b1e1c2e9d44b4b097c24d/household-v2) の far の番号。01〜09は先頭に0。形を底中心に合わせて配置。spear は 38 の長手方向 +X を +Z に回転 |
| house、ground | [daily-places-v1](https://github.com/clarityframework/bible-props/tree/a604d0b22e2c479f9e8d336826f694c04a2ffa7e/daily-places-v1) の assets/judea/house.glb の Wall と Paving。壁の切り口、床の厚みと色を調整 |
| hills | [eden-v1](https://github.com/proofgauge/terramesh/tree/eb5bb83ff1e1b5bc2f8704ecc57bf778072cbd8c/eden-v1) の assets/furrows.glb から Surface を間引き、外の起伏に使用 |
| boulder、rock | [mountains-rocks-v1](https://github.com/clarityframework/bible-props/tree/4a052697a7a91cac43fb730f9502e52fd44b1ff4/mountains-rocks-v1) の assets/chalk/outcrop.glb と basalt/seat.glb。寸法と見る位置に応じて頂点を間引き、石の色を調整 |
| town、steps、tree | [galilee-village-v1](https://github.com/clarityframework/bible-props/tree/a28851a386bbef535d52e62c0997b3ab0ff82d2a/galilee-village-v1) の models の basalt（平屋根の家、石段）、hall（オリーブ）。形を分離して配置。樹高と間隔は独自設定 |
| breadshop、clothshop、shopwall | 上記 daily-places-v1 の同じ階層の market.glb のパン、布、店の壁。位置を調整 |
| palace、rowhouse | [jerusalem-street-1c-v1](https://github.com/clarityframework/bible-props/tree/4a074682b701fdf6e80a2fd08b445fb9dcbfe27e/jerusalem-street-1c-v1) の street.glb の platform、Home-000。実景と異なる寸法、向きで使用 |
| cord、bar、block、shadow、plaster、curtain、flame | 個別の開口部に足りない吊りひも、桟、柱、戸枠、脇の塗壁、仕切り布、炎。箱と曲面から作った配置用の形 |
| cart、gate、cairn、well | [journeys-v1](https://github.com/clarityframework/bible-props/tree/629783cd26d62947c6223e71b58172af1ffe20d1/journeys-v1) の post（loaded-cart、gate）、spring（heaped-stones、empty-well）。原点と縮尺を調整。井戸は地下の石積みを除き、柱と器を地表にそろえた |

煙の位置と濃さは独自の数式で作成。気象の再現や火災規模の推定には使えない。

## 観察した資料

各場面の references に所蔵番号、作品名、観察点を記録した。メトロポリタン美術館の [Open Access](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) で公開された CC0 画像。画像自体や作品の形は使わず、人物と背景の重なり、影と空きの配分を比較した。年代や場所の根拠には使っていない。

- [Principal Doorway of the Carthusian Monastery, Burgos](https://www.metmuseum.org/art/collection/search/283154)
- [The Annunciation](https://www.metmuseum.org/art/collection/search/437490)
- [The Third-Class Carriage](https://www.metmuseum.org/art/collection/search/436095)
- [A Maid Asleep](https://www.metmuseum.org/art/collection/search/437878)
- [Dressing for the Carnival](https://www.metmuseum.org/art/collection/search/11116)
- [The Horse Fair](https://www.metmuseum.org/art/collection/search/435702)
- [The Oxbow](https://www.metmuseum.org/art/collection/search/10497)
- [Camp with Ambulance](https://www.metmuseum.org/art/collection/search/12029)
- [Heart of the Andes](https://www.metmuseum.org/art/collection/search/10481)
- [Traveling Players](https://www.metmuseum.org/art/collection/search/437142)
- [Charity](https://www.metmuseum.org/art/collection/search/437422)
- [Northeaster](https://www.metmuseum.org/art/collection/search/11130)
- [Young Woman with a Water Pitcher](https://www.metmuseum.org/art/collection/search/437881)
- [The Nile in front of the Theban Hills](https://www.metmuseum.org/art/collection/search/283148)

[Yale Film Analysis](https://filmanalysis.yale.edu/cinematography/) の広角と望遠の見え方、[Adobe の三分割法の解説](https://www.adobe.com/creativecloud/photography/discover/rule-of-thirds.html) の視線と空白の取り方を参照。説明文は転載していない。

[Python](https://docs.python.org/3/license.html) は PSF。確認画像を作る時だけ、[NumPy](https://numpy.org/doc/stable/license.html) は修正BSD、[Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) は HPND、[Embree 4](https://github.com/RenderKit/embree/blob/master/LICENSE.txt) は Apache-2.0、[Noto CJK](https://github.com/notofonts/noto-cjk) は SIL OFL。道具は配布していない。
