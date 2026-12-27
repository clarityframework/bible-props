# 出典と利用条件

2026年12月27日（UTC）に参照。[使用部品](使った部品.csv) の固定版を、同じ制作内の組み合わせ・調整・再収録の許可の範囲で使った。コードの MIT 表示は [LICENSE](LICENSE) に集約した。元の景観データや記録に新たな許諾を与えるものではない。

## 形、服、動き

|元|読んだものと加工|条件|
|---|---|---|
|[村](https://github.com/clarityframework/bible-props/tree/a28851a386bbef535d52e62c0997b3ab0ff82d2a/galilee-village-v1)|farm の地面、段畑、麦、樹木と basalt の家、井戸、陶灯の面・頂点色を利用。斜面の座る範囲、木の枝、木枠と壁の接合を修正。陶灯は一つを取り出し掌に合わせた|同一制作内の許諾。寸法の由来は元の資料.md|
|[門](https://github.com/clarityframework/bible-props/tree/3015fa16e26cba293f3c229fc776138b58266428/jerusalem-1c-v2)|既存の門と舗装を局所座標に変換し、石の上面をそろえた。元にいた人や小物は外した|同一制作内の許諾|
|[群衆](https://github.com/proofgauge/morphstage/tree/0102158df2a5698896d722df7228a3e1fc8b3928/listening-crowd-v1)|actor.hpp、geo.hpp、direct.py と stand200 の体格・姿勢。座位は配布コードで ground 200 と静聴のキーを展開。服の下を補い、袖口、肩掛け、裾、色、組み合わせ、首の支点を調整。比較用の最初の３枚にも利用|MIT|
|[立位の服](https://github.com/proofgauge/morphstage/tree/86ccac07b4f048a5a5e0c76da66a06301f09e190/robe-1c-v6) と [座る服](https://github.com/proofgauge/morphstage/tree/f059bff951f40032b95535ce802a2e418a30f173/seated-cloth-v1)|前者の裁断のひだ関数を移植。後者の 05-lean の24番の肩掛けの面・頂点・色を15人に合わせた。後者の NOTICE にある服だけの記録を使用し、人体、GNM、重みは不使用|MIT、元の [NOTICE](https://github.com/proofgauge/morphstage/blob/f059bff951f40032b95535ce802a2e418a30f173/seated-cloth-v1/NOTICE.md) 参照|
|[上体の動き](https://github.com/proofgauge/morphstage/tree/94acdb0a1a26249dee9663269b0b294f056fb095/motion-people-v4)|curves.npz の 22_04 の肩の方向だけを使った。120 Hz の27以上476未満の区間に由来。初期値を引き121時点に写し、0.68倍して門前の一人の首の向きに加算。生の記録や全身の軌跡は収録しない|[CMU](http://mocap.cs.cmu.edu/) の [利用条件](https://web.archive.org/web/20250107175851/http://mocap.cs.cmu.edu/)。製品への組み込み可。変換したものを含めデータ自体の転売不可|

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

元の配置にない独立した人物・建物・道具を足していない。主な物を１人、１灯、ひとまとまりの環境を各１と数えた場合、丘102/102、門15/15、夜41/41が上の既存部品を含む。描画面積の計測ではない。小枝の補修、脚の補完、空の遠い稜線と光はコードによる。人の集まり方、光、時刻、地面の起伏は構図のための選択。特定の場所を発掘図どおりに復原したものではない。

## 目視だけに使った資料

- Cleveland Museum of Art [1977.122](https://www.clevelandart.org/art/1977.122) の村の群像。人のまとまり、樹冠と地面の抜け。後代の風俗や衣装は採用しない。
- 同館 [1996.337](https://www.clevelandart.org/art/1996.337) の回廊写真。日向と陰の石肌、アーチと奥の明暗。両点とも館のデータの share_license_status が CC0。
- The Met [250355](https://www.metmuseum.org/art/collection/search/250355) の土製灯の把手。焼きむらと縁の明度だけを見た。灯全体の形の根拠にはしていない。[Open Access](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) の CC0、館のデータでも isPublicDomain を確認。

写真と絵の画素の転用・再配布なし。外部の生成画像は使っていない。

## 描画、検査、道具

- [屋外の描画](https://github.com/clarityframework/bible-props/tree/dcee1c8a00818a96a389ffcbf0428cfc91047993/polish-eden-v1) の GLB 読み書き、光、カメラ、比較ページ、等身大の計測を改修。動画の検査は同版経由で [四筋の流れ](https://github.com/proofgauge/terramesh/tree/eb5bb83ff1e1b5bc2f8704ecc57bf778072cbd8c/eden-v1) から。MIT。
- [場面の組み合わせ](https://github.com/clarityframework/bible-props/tree/696a43ac2ef94e5a8fb99c8de9d3cd0c20aed476/polish-paul-journeys-v1) の parts.py、contact.cpp、frames.py、validate.cjs を利用。動画の解像度を変更。MIT。
- Python は PSF、NumPy と SciPy は BSD、Pillow は HPND 系、Embree 4、OpenCV、glTF Validator は Apache-2.0。Node.js と Ruff は MIT。Make、GCC は GPL、libgomp には GCC Runtime Library Exception が適用される。FFmpeg は構成によって LGPL または GPL、ここで使った libx264 有効版と x264 は GPL。外部の実行ファイルは含めていない。
