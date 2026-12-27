# 資料と使用条件

2026年12月27日 UTC に確認。比較用の絵と写真は [鑑賞ノート](鑑賞ノート.md) の各２点。クリーブランド美術館 [Open Access](https://www.clevelandart.org/open-access) の個別の CC0 表示を確認し、光の分布と遠近を観察した。画素や形を作品から取り込んでいない。

映像の考え方は Yale Film Analysis の [Cinematography](https://filmanalysis.yale.edu/cinematography/) のレンズと仰俯角、[Mise-en-scène](https://filmanalysis.yale.edu/mise-en-scene/) の空間の深さ、人物と照明の関係を参照した。公開解説を読むだけにとどめ、図版は使っていない。

## 既存の形とコード

下記は同じ制作内の部品を調整して組み合わせる許可の範囲で使用。リンク先のフォルダが extract.py の入力。モデルの出典と権利表示は元の部品に従う。新規コードは [MIT](LICENSE)。過去の部品を改めて CC0 にするものではない。

|固定版と枝|使用箇所と条件|
|---|---|
|[delivery-listening-crowd-v1](https://github.com/proofgauge/morphstage/tree/0102158df2a5698896d722df7228a3e1fc8b3928/listening-crowd-v1)|points/stand200.npz の体格と立位。静聴姿勢を ground の配列から展開。MIT|
|[delivery-polish-crowds-v1](https://github.com/clarityframework/bible-props/tree/8336d07bbef3550aa93658e193446ca4d6ce62a5/polish-crowds-v1)|上記の人物と衣の生成、座位と腕の再配置、形の読込、三角形検査、投影計算を利用。MIT。動作記録は読んでいない|
|[delivery-galilee-village-v1](https://github.com/clarityframework/bible-props/tree/a28851a386bbef535d52e62c0997b3ab0ff82d2a/galilee-village-v1)|models/quay.glb の Skiff を抽出。外皮と足場を加えた。制作内の再利用許可|
|[delivery-household-v2](https://github.com/proofgauge/propmesh/tree/3246449f5a46a5837a1b1e1c2e9d44b4b097c24d/household-v2)|near の 04、15、19、20、21、44 を軽量化。15 は予備。制作内の再利用許可|
|[delivery-writing-v1](https://github.com/proofgauge/propmesh/tree/16e279bd42416f567bf3c9f1a78f60ba1e7a7bb8/writing-v1)|assets/papyrus.glb の紙。制作内の再利用許可|
|[delivery-olive-grove-v4](https://github.com/proofgauge/terramesh/tree/e41f8863e3778bf11b9788e8c8617ffaf5c170ab/olive-grove-v4)|assets/grove.glb の Olive 07 の幹。葉の塊は枝の点群から手続き生成。MIT|

新たに足した床、丘、壁、柱、樹冠、火、空、光と陰は数式または三角形で生成。実寸の記録がない場面は構図のための仮寸法。人物は材質を分けたまま頂点を平均し、衣を粗くした配置用の形。

## 実行環境

- [Python](https://www.python.org/psf/license/) は PSF、[NumPy](https://numpy.org/doc/stable/license.html) と [SciPy](https://scipy.org/) は BSD 系、[Pillow](https://pillow.readthedocs.io/en/stable/about.html#license) は HPND 系。実行時に使用。
- [Embree 4](https://github.com/RenderKit/embree) は Apache 2.0。動的リンク先を別途用意する。実行ファイルは含まない。
- [Noto CJK](https://github.com/notofonts/noto-cjk) は SIL OFL 1.1。一覧の文字だけに使用し、フォント本体は同梱しない。

[delivery-layouts-speaker-crowd-v1](https://github.com/clarityframework/bible-props/tree/7bc44aaa87fba47ac569c06efe8bc9e7368d1f37/layouts-speaker-crowd-v1) の配置表、軽量な形、作図、検査、一覧を再利用。上の６点はその形とコードの由来。今回使わない形も差し替え用として含む。

[delivery-constantinople-7c-v1](https://github.com/clarityframework/bible-props/tree/3c2035ed574aad1b4cf810d1ce3cada27e64e806/constantinople) の hall/Hall.glb から Imperial_seat と Seat_L1_01、hall/seats.json から座面の中心と向き、cell/Cell.glb から Reed_pen と Inkwell を使用。制作内の再利用許可により抽出し、簡略化と色替えを施した。着席時は人物生成の hall と姿勢番号３を使い、腰の下の布を曲面にした。箱型の座席と背、壇、筆記台、書見台、光を通す格子と石床の意匠はここで設計した。建物の推定寸法は史料値ではない。
