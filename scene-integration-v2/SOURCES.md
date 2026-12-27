# 出どころと許諾

[入力ファイルと版](使った部品.csv) ・ [元の画像](original/参照.csv)

- bible-props は github.com/clarityframework、morphstage は github.com/proofgauge。元の部品と比較図の権利者から、この組立への複製・改変・組み込みの許諾を得ている。個別ライセンスが無い入力の他用途への再許諾は含まない。元の画像は表示寸法を揃えた。
- 自作コードは [MIT](LICENSE)。衣服・体・対話動作、描画基盤の改造は [MIT](rights/morphstage.txt)。現代服の体は加工済み表面をさらに軸変換して色と動きを転写。[使用条件](rights/NOTICE.md) と [Apache-2.0](rights/Apache-2.0.txt) を保持。広間は [MIT](rights/lake.txt)。大気は [MIT](rights/air.txt)。
- Python は PSF、NumPy と SciPy は BSD-3-Clause、Pillow は HPND、fast-simplification は MIT、GCC と OpenMP は GPL-3.0 と実行時例外、Embree 4 は Apache-2.0、ImageMagick は ImageMagick License、gltf-validator は Apache-2.0。実行ファイルは含まない。
- [The Met Open Access](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) の CC0 公開画像 437603、286958、289024、287924、287638 と人物の影、柱の暗部、水の明るさを目視で比較。画像は取り込み・収録ともなし。

## 加工した範囲

- [部品一覧](使った部品.csv) には同じ場所の別棟、同じ型用の試着体、空と波、動作の点列も記載した。比較元は delivery-scene-integration-v1。入力で共通する枝は delivery-modern-places-v1。前回の灰色の比較人形を外し、各衣装と同じ系列の身体を使う。14枚の [札](cards) に個別の版と利用条件がある。
- GLBの節点の変換行列、形、材料を読み取り、繰り返す網目と画像の重複をまとめた。色と法線を量子化し、必要な場所で裏を張った。素材画像は sources/m に元のバイト列を保存した。話し手の表面は配布元のコードと点列で生成。元の胴、腕と顔の動作を立位へ部分的に転写した。灯、空の補間、陰影はコードによる。外部の写真や人物の収録音は含まない。
- FFmpeg と ffprobe は LGPL-2.1以降、使用した libx264 対応ビルドと x264 は GPL-2.0以降。Node.js は MIT、Blender は GPL、Playwright は Apache-2.0、Chromium は BSD 系。検査に使った Numba は BSD-2-Clause、OpenCV は Apache-2.0。これらの道具本体は配布しない。
