# 参照値と利用条件

## 形と数

外部の画像、形状ファイル、音声を場面に埋め込んでいない。別の建物に属する寸法は組み合わせの手掛かりで、特定遺構の同一時点を復原したものではない。

|出典・版|用いた部分|条件|
|---|---|---|
|[rome-1c-4c-v1](https://github.com/clarityframework/bible-props/tree/fd10876c888214a29cdc010f3e7536e6a75d6215)|借家の幅5.76、奥行6.43、高さ3.467、戸の開口1.302×2.737、8枚の板、半径92mmの環|寸法と構成を参照。原ファイルの再配布許諾を仮定せず、独自に作図|
|[early-church-v1](https://github.com/clarityframework/bible-props/tree/cb35489610be566cfc24647ad07652d7e9ab9f9a)|墓の棚の間隔0.555と区画1.96、水槽1.82×2.06・底−0.46、法廷幅12.702と高さ6.36・壇0.604、長堂の柱心±4.904、窓間隔3.2|同上。法廷の中心を原点に戻し、長堂の天井と屋根を閉じた|
|[worship-scenes-v2](https://github.com/clarityframework/bible-props/tree/5334d983134c7578959926715ea25113c0a1ad9a)|homecup と basin の座高0.44、卓の周りの位置、洗礼の向きと見守る配置|同上。卓の中央2人を置換。水槽際と柱の間隔を調整|
|[robe-1c-v6](https://github.com/proofgauge/morphstage/tree/86ccac07b4f048a5a5e0c76da66a06301f09e190)|短い仕事着、足首丈0.097〜0.107、斜めの上衣の構成。各姿勢に輪郭を張り直した|MIT、通知は LICENSE|
|[table-meal-motion-v1](https://github.com/proofgauge/morphstage/tree/258c423df81826586de980e422efad44e1581458)|offer の80コマ目、2人の68点と左右のパンの中心。src/offer.json に収録。Yを1.312mずらして使う|MIT、同じ通知|
|[easter-morning-v1](https://github.com/clarityframework/bible-props/tree/88ecffdb68f206b7b8ef40e4e00c711a01635f3a)|同じ制作者の光線交差の呼び出しと映像の数値検査コードを改訂|この版のコードと生成物は MIT|

## 見比べ専用

The Metropolitan Museum of Art の [Open Access](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) で各作品の公開フラグが真であることを確認。[CC0](https://creativecommons.org/publicdomain/zero/1.0/)。公開されている写真を横に置いて見た。画像の配布・貼り付けなし。時代の違う作例を当時の制度や服の根拠にはしない。

|対象|資料と比較した所|
|---|---|
|戸口|[252893](https://www.metmuseum.org/art/collection/search/252893) 50〜90年頃、陶製ランプの高さ48・幅89・長さ140mm、縁と把手。[250705](https://www.metmuseum.org/art/collection/search/250705) 1〜2世紀、肩からの布の落ち方|
|食卓|[459131](https://www.metmuseum.org/art/collection/search/459131) 1325年頃の板絵。前後の人、器と手を読む余地のみ|
|墓道|[286161](https://www.metmuseum.org/art/collection/search/286161) 1862年の別都市の地下の写真。明暗と壁の密度のみ。骨の積み方は模していない|
|水槽|[447587](https://www.metmuseum.org/art/collection/search/447587) 5〜6世紀の布。柱に挟まれた平面の色の分け方のみ。星は自作|
|法廷|[631016](https://www.metmuseum.org/art/collection/search/631016) 1861年頃のローマの遺構写真。石壁、開口の影、人物比|
|長堂|[289024](https://www.metmuseum.org/art/collection/search/289024) 1858年以前の回廊。柱の重なりと影のみ。中庭を建物の設計根拠にはしていない|

## 動かす道具

いずれも別途導入する道具。実行ファイルやライブラリを同梱しない。

|用途|利用条件|
|---|---|
|Python 3.12、NumPy 2.3.5、SciPy 1.17.0、Pillow 13.0|PSF、BSD-3-Clause、BSD-3-Clause、HPND|
|G++ 14、OpenMP、Embree 4|GPL-3.0 と実行時例外、libgomp の同例外、Apache-2.0|
|FFmpeg、libx264|構成により LGPL / GPL。ここでは GPL 版を外部コマンドとして使用|
|ImageMagick 6 montage|ImageMagick License。比較用の並置だけ|
|Node.js と gltf-validator|MIT と Apache-2.0。任意の書き出し確認|
|ブラウザの動作試験|Chromium の BSD 系、Playwright の Apache-2.0。試写は通常のブラウザのみで動く|
