# 部品と利用条件

[使った部品の一覧](使った部品.csv) に入力名と固定版を記録した。直接の入力は次の5組。見える部品はすべて元の形を読み込んでおり、地形の裏を閉じる面以外に新しい物体の形は足していない。

| 入力 | 由来と変更 |
|---|---|
| [east-africa-church-v1](https://github.com/clarityframework/bible-props/tree/ed9cca36df7413759eb0023d8fe9d567630806b5/east-africa-church-v1) | 同じプロジェクトで利用・改変・再収録の許可を得て使用。建築と地面の GLB、焼き付けた色、ランプ、簡易描画、形の入出力、接地。人物を差し替え、配置と光を調整。外周を切り、見えない樹林を外した |
| [terrain-v1](https://github.com/clarityframework/bible-props/tree/6f7909c349d02d09f772806fcd50a27f7dd01158/terrain-v1) | 同じ許可。山脈の頂点と色を必要な範囲で切り出して縮小し、谷につないだ。高昌を測った地形ではない |
| [mountains-rocks-v1](https://github.com/clarityframework/bible-props/tree/4a052697a7a91cac43fb730f9502e52fd44b1ff4/mountains-rocks-v1) | 同じ許可。玄武岩の転石を小さくして縁に置いた |
| [robe-7c-v1](https://github.com/proofgauge/morphstage/tree/5121c73882a3861394711bccdc240f2fdeffb703/seventh) | MIT。体と衣、靴、関節の立ち姿を抽出。頭巾をかぶった人と下ろした人に同じ膝の補正を施し、色を変更。靴を除く衣装を再縫製する処理はない |
| [listening-crowd-v1](https://github.com/proofgauge/morphstage/tree/0102158df2a5698896d722df7228a3e1fc8b3928/listening-crowd-v1) | MIT。集団の最初の時点の6人の位置を行列に変換。足の運びを移植したものではない |
| [GNM Body 4.0](https://github.com/google/GNM/blob/69a73d4e70c0daacdb2af9e71cc8e52260868781/LICENSE) | Apache-2.0。元の服の生成に使う体。体表と目だけを抽出。口内の別素材と未使用頂点は収録せず、膝と高さと座標を変換。[利用条件](LICENSE.GNM) を保持。モデルの重みや訓練用の記録は付属しない |

今回のコード、接触検査、点滅検査の利用条件は [MIT](LICENSE)。引用した元資料・制作用の入力は各条件に従う。別の用途で元の素材を単独再配布する許諾はここでは扱わない。

## 比べた資料と年代

| 場所 | 確かな範囲と推定 |
|---|---|
| 岩窟の朝 | [ラリベラの岩窟群](https://whc.unesco.org/en/list/18/) に基づく元データの13世紀初頭の想定。約22×23mの掘り下げと三重の屋根十字を継承。朝の色と服は推定 |
| 東の門 | [高昌の遺構](https://www.travelchinaguide.com/attraction/xinjiang/turpan/gaochang.htm) を参照した元の城壁と門。8世紀半ばを想定。屋台、藍と黄土の着色や山の位置は仮置き |
| 柱廊 | [上エジプトの修道院](https://en.wikipedia.org/wiki/White_Monastery) を参考にした元の三廊。6世紀前半を想定。屋根、列、夜の照明は想像を含む |

収蔵品写真はメトロポリタン美術館の [Open Access](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) の CC0 を確認。戸口と布 [283154](https://www.metmuseum.org/art/collection/search/283154)、川と地平 [283148](https://www.metmuseum.org/art/collection/search/283148)、暖色の断片 [448840](https://www.metmuseum.org/art/collection/search/448840) と並べて確認した。19世紀の写真と8〜9世紀の断片は材質と光の照合に限る。画像は取り込んでいない。服は7世紀の試作を長衣と肩掛けの類型として使った。各地の正確な裁断を証明する資料ではない。

## 道具

実行環境のパッケージを使う。外部のプログラムは配布しない。[Embree 4](https://github.com/RenderKit/embree/blob/master/LICENSE.txt) は Apache-2.0。

| 使用箇所 | 道具と条件 |
|---|---|
| 生成・読み戻し | [Python](https://docs.python.org/3/license.html) は PSF、[NumPy](https://numpy.org/doc/stable/license.html) と [SciPy](https://github.com/scipy/scipy/blob/main/LICENSE.txt) は修正BSD系、[Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) は HPND |
| コンパイル | [GCC](https://gcc.gnu.org/onlinedocs/libstdc++/manual/license.html) は GPLv3 系、標準ライブラリにはランタイム例外。[GNU Make](https://www.gnu.org/software/make/) は GPLv3 以降 |
| 動画 | [FFmpeg と ffprobe](https://ffmpeg.org/legal.html) は構成に応じて LGPL または GPL。ここでは GPL 構成で [x264](https://www.videolan.org/developers/x264.html) を利用。H.264 の利用条件は配布先で確認する |
| 別系統の検査 | [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) は Apache-2.0、[Node.js](https://github.com/nodejs/node/blob/main/LICENSE) は MIT と同梱物の各条件。いずれも検査時のみ |


組み直す時だけ、上流の姿勢生成用に [GNM 変換コード](https://github.com/proofgauge/morphstage/blob/b33712c8facedd6fec6c865a086f899a95612d4a/tools/export_gnm.py)（MIT）と手元の入力を使う。比較用の並べ替えには [ImageMagick](https://imagemagick.org/script/license.php) を使用。
