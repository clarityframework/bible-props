# 入力と条件

確認日 2026-12-27 UTC。カメラ、照明、物の倍率と置き方、比例寸法、影のための仮設物は独自設定（ours）。歴史上の特定の場所を測量した値ではない。以下の既存部品は権利者の利用許可を受け、確認用に読み込んだ。元の形や画像は配布物に含めない。今回の配置データと読み取りコードは [MIT](LICENSE)。

| source | 確認用に使った公開版と扱い |
|---|---|
| 人物の動作名と末尾の数字 | [robe-1c-v6](https://github.com/proofgauge/morphstage/tree/86ccac07b4f048a5a5e0c76da66a06301f09e190/robe-1c-v6) の動作名と0からのコマ番号。MIT。身長、座った時の位置、体表と長衣を利用。元の [GNM Body 4.0](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/LICENSE) は Apache-2.0。体表を軽量化し、色、向きと配置を変更 |
| 数字 | [household-v2](https://github.com/proofgauge/propmesh/tree/3246449f5a46a5837a1b1e1c2e9d44b4b097c24d/household-v2) の far の番号。01〜09は先頭に0。形を底中心に合わせて配置 |
| house、ground | [daily-places-v1](https://github.com/clarityframework/bible-props/tree/a604d0b22e2c479f9e8d336826f694c04a2ffa7e/daily-places-v1) の assets/judea/house.glb の Wall と Paving。壁の切り口、床の厚みと色を調整 |
| hills | [eden-v1](https://github.com/proofgauge/terramesh/tree/eb5bb83ff1e1b5bc2f8704ecc57bf778072cbd8c/eden-v1) の assets/furrows.glb から Surface を間引き、外の起伏に使用 |
| letter、codex | [writing-v1](https://github.com/proofgauge/propmesh/tree/16e279bd42416f567bf3c9f1a78f60ba1e7a7bb8/assets) の同名の形。文字は転用せず紙と板の厚みを利用 |
| boulder、rock | [mountains-rocks-v1](https://github.com/clarityframework/bible-props/tree/4a052697a7a91cac43fb730f9502e52fd44b1ff4/mountains-rocks-v1) の assets/chalk/outcrop.glb と basalt/seat.glb。寸法と見る位置に応じて頂点を間引き、石の色を調整 |
| town、ruin、tree、water、boat | [galilee-village-v1](https://github.com/clarityframework/bible-props/tree/a28851a386bbef535d52e62c0997b3ab0ff82d2a/galilee-village-v1) の models の basalt（平屋根の家）、hall（オリーブ）、quay（水面、船）。形を分離して配置。樹高、間隔と水面の範囲は独自設定。ruin は town の片側の高さを約32%まで縮めて屋根の輪郭を落とした物 |
| sand | 地面は ground と同じ床板の外形を調整し、土色を当てた |
| bar、block、shadow、plaster、curtain、flame | 個別の開口部に足りない桟、柱、戸枠、脇の塗壁、仕切り布、炎。箱と曲面から作った配置用の形 |
| white2、white3、white5 | [far-battles-v1](https://github.com/clarityframework/bible-props/tree/d7e5d0925632dca214a7c6ad05ca47f82f77281e/far-battles-v1) の runners.glb の road-0、road-4、road-12。元の進行方向+X を−Yへ回転し、色と位置を調整。遠景用の歩幅と輪郭を利用 |

## 観察した資料

各場面の references に所蔵番号、作品名、観察点を記録した。メトロポリタン美術館の [Open Access](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) で公開された CC0 画像。画像自体や作品の形は使わず、人物と背景の重なり、影と空きの配分を比較した。年代や場所の根拠には使っていない。

- [By the Seashore](https://www.metmuseum.org/art/collection/search/437430)
- [Northeaster](https://www.metmuseum.org/art/collection/search/11130)
- [Camp with Ambulance](https://www.metmuseum.org/art/collection/search/12029)
- [The Annunciation](https://www.metmuseum.org/art/collection/search/437490)
- [The Nile in front of the Theban Hills](https://www.metmuseum.org/art/collection/search/283148)
- [Heart of the Andes](https://www.metmuseum.org/art/collection/search/10481)
- [Principal Doorway of the Carthusian Monastery, Burgos](https://www.metmuseum.org/art/collection/search/283154)
- [A Maid Asleep](https://www.metmuseum.org/art/collection/search/437878)
- [An Artist Painting a Heraldic Shield in a Cabinet of Curiosities](https://www.metmuseum.org/art/collection/search/437139)
- [The Horse Fair](https://www.metmuseum.org/art/collection/search/435702)
- [The Third-Class Carriage](https://www.metmuseum.org/art/collection/search/436095)
- [Traveling Players](https://www.metmuseum.org/art/collection/search/437142)
- [The Gulf Stream](https://www.metmuseum.org/art/collection/search/11122)
- [The Oxbow](https://www.metmuseum.org/art/collection/search/10497)
- [Young Woman with a Water Pitcher](https://www.metmuseum.org/art/collection/search/437881)
- [Young Woman with a Lute](https://www.metmuseum.org/art/collection/search/437880)
- [The Musicians](https://www.metmuseum.org/art/collection/search/435844)

[Yale Film Analysis](https://filmanalysis.yale.edu/cinematography/) の広角と望遠の見え方、[Adobe の三分割法の解説](https://www.adobe.com/creativecloud/photography/discover/rule-of-thirds.html) の視線と空白の取り方を参照。説明文は転載していない。

[Python](https://docs.python.org/3/license.html) は PSF。確認画像を作る時だけ、[NumPy](https://numpy.org/doc/stable/license.html) は修正BSD、[Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) は HPND、[Embree 4](https://github.com/RenderKit/embree/blob/master/LICENSE.txt) は Apache-2.0、[Noto CJK](https://github.com/notofonts/noto-cjk) は SIL OFL。道具は配布していない。
