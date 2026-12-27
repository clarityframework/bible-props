# 使用条件と来歴

[使った部品.csv](使った部品.csv) に場面別の枝名・版・ファイルを固定した。下表の既存部品は権利者が複製・改変・組込みを許諾した範囲で使用。個別許諾の資料をパブリックドメインとは扱わない。新規のコードと小舟は [MIT](LICENSE)。

|入力|使用範囲と条件|
|---|---|
|[nicaea-325-v1](https://github.com/clarityframework/bible-props/tree/51ada303d94962e760ded3b706b305aa135f8727/nicaea-325-v1)|[MIT](rights/lake.txt)。長堂・机・岸・荷の三角形、画像、配置、見本4枚、描画コードと照明値。切り出し、部材の長さ、色、反射と影、視点を変更|
|[early-church-v1](https://github.com/clarityframework/bible-props/tree/cb35489610be566cfc24647ad07652d7e9ab9f9a/early-church-v1)|個別許諾。Domus 下段の巻物と紐|
|[writing-v1](https://github.com/proofgauge/propmesh/tree/16e279bd42416f567bf3c9f1a78f60ba1e7a7bb8)|個別許諾。tools の葦筆等のメッシュを配置し直した|
|[seated-cloth-v1](https://github.com/proofgauge/morphstage/tree/f059bff951f40032b95535ce802a2e418a30f173/seated-cloth-v1)|MIT。再生関数と衣生成関数から得た4姿勢を軽量化し、座高、肩の向きと色を調整。元の共通素体の加工面は Apache-2.0。[元の通知](rights/NOTICE.md) と [原文](rights/Apache-2.0.txt) を保持。重みは同梱しない|
|[listening-crowd-v1](https://github.com/proofgauge/morphstage/tree/0102158df2a5698896d722df7228a3e1fc8b3928/listening-crowd-v1)・[speaking-body-v1](https://github.com/proofgauge/morphstage/tree/8d6cffeb9ffb809e0a759cc5e94bc15c9e61a27e/speaking-body-v1)|MIT。聴衆の位置列から肩の回旋を移植。話者の実装に話す姿勢列を渡し、体、衣、目、髪、手と靴の面、関節点と首の変化量を保存|
|[polish-early-church-v1](https://github.com/clarityframework/bible-props/tree/cec737d2db84deeb66dc9236c267bc324dc31a7c/polish-early-church-v1)|MIT。比較ページ、動画検査、視線と床の検査を3組用に変更|
|[館の公開条件](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access)・[250705](https://www.metmuseum.org/art/collection/search/250705)・[252893](https://www.metmuseum.org/art/collection/search/252893)・[241305](https://www.metmuseum.org/art/collection/search/241305)|The Met Open Access。公開記録の isPublicDomain が真の CC0 資料。衣の石彫、土製の灯器、土製舟模型と輪郭を目視比較。写真や形を取り込んでいない|
|Python、NumPy、SciPy、Pillow、Embree 4|PSF、BSD-3-Clause、BSD-3-Clause、HPND、Apache-2.0。計算・書き出し・光線追跡|
|g++、libgomp、FFmpeg、x264、ImageMagick、glTF Validator|GCC は GPLv3+、ランタイムに GCC 例外あり。FFmpeg は x264 対応版で GPL、x264 は GPLv2+。比較組版は ImageMagick License、形式検査は Apache-2.0。各ツールのバイナリは同梱しない|
|fast-simplification 0.2.0|MIT。入力の再抽出時のみ|

## 年代を判断する範囲

基準は [元の資料表](https://github.com/clarityframework/bible-props/blob/51ada303d94962e760ded3b706b305aa135f8727/nicaea-325-v1/資料.md)。長手方向に両側の席を置く記録に従い片側を見せる。座席数や色は推定。後世の高い冠や制服、近代の背もたれを足さない。隣の机は元の清書用羊皮紙（325年形の冒頭）、ろう板、鉄筆、葦筆、油灯。後世の本文、紙の本、電灯は置いていない。本文の校訂はしていない。湖では手荷物・壺・巻物と木の小舟。舟の寸法、衣の色、荷と建物の位置は復元案。実景・個人・儀礼を同定しない。

## 入力だけを作り直す場合

通常は sources 内の展開済み数表を使用。元の指定版が手元にあり、変更を反映したい場合だけ、別の作業コピーで次を実行する。各変数は上表の部品のルートへの絶対パス。SEAT は先にその README に従ってビルドし、GNM は元の実行用ディレクトリ。これらは通常の描画には不要。

```sh
mkdir -p work sources/figures
python importers/source.py "$LAKE" "$HOUSE" "$PEN"
GNM="$GNM" python importers/outfit.py "$SEAT"
g++ -shared -O3 -fPIC -I"$SPEECH/src" importers/talk.cpp -o work/talk.so
python importers/talk.py "$SPEECH" "$CROWD"
```

灯と微粒子の座標は sources/lamp に保存。位置を変えた入力を使う場合はこの座標も同じ変換で更新する。再抽出時の三角形の簡略化はライブラリの版で変わり得る。
