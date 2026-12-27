# 入力と利用条件

確認日 2026-12-27 UTC。[部品表](使った部品.csv) の各版を使用。入力の改変・複製・組み合わせは権利者の許可に基づく。各入力を単独で再配布する場合は元の利用条件を参照。

| 元の版 | 取り込んだ物と変更 |
|---|---|
| [galilee-village-v1](https://github.com/clarityframework/bible-props/tree/a28851a386bbef535d52e62c0997b3ab0ff82d2a/galilee-village-v1) | 水がめを分離し、位置と倍率を修正 |
| [daily-places-v1](https://github.com/clarityframework/bible-props/tree/a604d0b22e2c479f9e8d336826f694c04a2ffa7e/daily-places-v1) | 家、食堂、店の床、石壁、染め布、油灯と埋め込み画像。灯を移動し、床の目地と背景を調整 |
| [hands-on-things-v2](https://github.com/proofgauge/morphstage/tree/8e18080999acf4718538d315a93eef84618c70bf/hands-on-things-v2) | MIT。網を繕う68番の姿勢、長衣、針と糸。針端を閉じて腕と網の接触を修正 |
| [table-meal-motion-v1](https://github.com/proofgauge/morphstage/tree/258c423df81826586de980e422efad44e1581458/table-meal-motion-v1) | MIT。注ぐ80番の姿勢と食器。古い形の長衣に合わせ、肩・手首を固定して肘を回転。落ちる水の点列から水面を作成 |
| [motion-people-v4](https://github.com/proofgauge/morphstage/tree/94acdb0a1a26249dee9663269b0b294f056fb095/motion-people-v4) | MIT。生地をこねる18番の姿勢と卓、服、生地。下記の表示を維持。生地の高さを変更 |
| [seated-cloth-v1](https://github.com/proofgauge/morphstage/tree/f059bff951f40032b95535ce802a2e418a30f173/seated-cloth-v1) | 椅子を読み込み、座る2人の姿勢に合わせて脚の高さと位置を調整 |
| [robe-1c-v6](https://github.com/proofgauge/morphstage/tree/86ccac07b4f048a5a5e0c76da66a06301f09e190/robe-1c-v6) | MIT。子どもの0番の姿勢と服。向き、髪と長衣の色を変更 |
| [household-v2](https://github.com/proofgauge/propmesh/tree/3246449f5a46a5837a1b1e1c2e9d44b4b097c24d/household-v2) | 焼いたパン、かごと小壺。地面と卓に合わせて配置 |
| [GNM Body 4.0](https://huggingface.co/google/gnm-v4) と [実装](https://github.com/google/GNM/tree/69a73d4e70c0daacdb2af9e71cc8e52260868781) | こね手と子どもの体表。座標変換、姿勢固定と色の編集。重みや口内用の別素材は含めない。[Apache-2.0](LICENSE.GNM) |

今回のコードは [MIT](LICENSE)。形の入出力と光の計算、検査は同じ制作で書いた物を転用。身長に合わせた姿勢を固定した。元の動きの記録や変換用のモデルを再収録していない。

## 元の動きの表示

- The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
- [The 100STYLE Dataset — original dataset and creator credits](https://doi.org/10.5281/zenodo.8127870) · [Real-Time Style Modelling of Human Locomotion via Feature-Wise Transformations and Local Motion Phases](https://doi.org/10.1145/3522618) · [BVH retarget and conversion credits](https://github.com/orangeduck/100style-retarget/tree/dd49acf977a2be05f76d56b36f8d3d8324d4c092). Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Extracted, normalized, retimed and retargeted from the modified BVH edition. No endorsement implied. 著者表示は上記の原著・配布元への直接リンクで示す。[ライセンス第3条](https://creativecommons.org/licenses/by/4.0/legalcode.en)に従い、改変した旨と利用条件も示す。

CMU のデータは作品内に利用可、記録自体は変換後も転売不可。元の記録別の条件は上記 motion-people-v4 の SOURCES.md にある。

## 目で比べた物

[1世紀の住宅例](https://travelrova.co.il/language/en/the-priestly-homes-the-herodian-quarter/) は部屋の元資料。東地中海の石造室内を想定。形と色の見比べにはメトロポリタン美術館の [Open Access](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) の CC0 写真を使用。地域・年代が離れた物は質感や輪郭の参考に限った。写真は配布物に使用していない。

| 所蔵品 | 台帳の年代 | 見た箇所 |
|---|---|---|
| [548984](https://www.metmuseum.org/art/collection/search/548984) | ca. 1491–1473 BCE | パンの表面と窪み |
| [545762](https://www.metmuseum.org/art/collection/search/545762) | ca. 1st century BCE–4th century CE | かごのほつれ |
| [327358](https://www.metmuseum.org/art/collection/search/327358) | ca. 800–600 BCE | 水差しの取っ手と色 |
| [246456](https://www.metmuseum.org/art/collection/search/246456) | 2nd–5th century CE | 針の先、穴、長さ |
| [252893](https://www.metmuseum.org/art/collection/search/252893) | ca. A.D 50‒90 | 油灯の縁と芯 |
| [250092](https://www.metmuseum.org/art/collection/search/250092) | ca. 2nd–3rd century CE | 油つぼの肩と艶 |

## 道具

実行環境のパッケージを使う。外部のプログラムは配布しない。[Embree 4](https://github.com/RenderKit/embree/blob/master/LICENSE.txt) は Apache-2.0。

| 使用箇所 | 道具と条件 |
|---|---|
| 生成・読み戻し | [Python](https://docs.python.org/3/license.html) は PSF、[NumPy](https://numpy.org/doc/stable/license.html) と [SciPy](https://github.com/scipy/scipy/blob/main/LICENSE.txt) は修正BSD系、[Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) は HPND |
| コンパイル | [GCC](https://gcc.gnu.org/onlinedocs/libstdc++/manual/license.html) は GPLv3 系、標準ライブラリにはランタイム例外。[GNU Make](https://www.gnu.org/software/make/) は GPLv3 以降 |
| 動画 | [FFmpeg と ffprobe](https://ffmpeg.org/legal.html) は構成に応じて LGPL または GPL。ここでは GPL 構成で [x264](https://www.videolan.org/developers/x264.html) を利用。H.264 の利用条件は配布先で確認する |
| 別系統の検査 | [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) は Apache-2.0、[Node.js](https://github.com/nodejs/node/blob/main/LICENSE) は MIT と同梱物の各条件。いずれも検査時のみ |
