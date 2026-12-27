# 道と野営地の出典と条件

## 第2版で追加したもの

2026-12-27 に確認。[同一リポジトリの第1版](https://github.com/clarityframework/bible-props/tree/629783cd26d62947c6223e71b58172af1ffe20d1/journeys-v1)のコードを作業元に使った。変更前の絵はその版を再実行して生成した。新旧の素材、文字、植物、地形、画像はすべて数値から生成。配布写真や外部の立体素材は使っていない。比較画面の操作部は[同じリポジトリの街区比較](https://github.com/clarityframework/bible-props/blob/3015fa16e26cba293f3c229fc776138b58266428/jerusalem-1c-v2/gallery.html)を転用。追加分も同プロジェクトの条件による。

|項目|見たもの|制作上の判断|
|---|---|---|
|道と岩|Met [シナイの谷 260957](https://www.metmuseum.org/art/collection/search/260957) で岩肌の節、稜線の濃淡と足元の石の密度を比較|地層の数、割れ方、路面の幅、轍の間隔、靴跡、埋まり率は設計値（ours）。特定の岩壁の再現を意味しない。|
|岸|Met [水辺の写真 266375](https://www.metmuseum.org/art/collection/search/266375) の浅い縁と石の分散|水位、深さ、岸の形、葦の密度、透明度は ours。|
|林|Met [冬の森 438816](https://www.metmuseum.org/art/collection/search/438816) の細い枝の重なりを確認|個々の樹種を同定する根拠にはしていない。樹高、雪の厚さ、松の枝ぶりは ours。|
|石の道|Met [アッピア街道の遠景 376799](https://www.metmuseum.org/art/collection/search/376799) と[敷石の版画 416047](https://www.metmuseum.org/art/collection/search/416047) で遠景の空きと舗石の形を確認|旧版の敷石を保持。墓の個数・形・場所、植生の分布は ours。|
|野営|下記の第1版の織り幅と継ぎ目を引き継いだ|倍率、向き、家族数、繕い、甕、荷、焚き跡、通路は ours。軍営など特定の配置を示さない。|

Met の比較用資料はコレクション API の isPublicDomain が true であることと [Open Access の CC0 条件](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) を確認した。目視だけに使い、写真・版画を部品や ZIP に入れていない。以下は元の寸法と出典の記録。

## 第1版から引き継いだ資料

参照日 2026-12-27。外部資料から利用したのは寸法・形状・短い距離表記の事実。本文、撮影画像、既製の立体、字形データは組み込んでいない。

|対象|資料の数値と根拠|採った形と限界|
|---|---|---|
|直線路と曲線路|[古代の道路網](https://www.britannica.com/technology/Roman-road-system) の直線部最小8ローマ尺、曲線部は倍の記載。[道路の幅と構成](https://en.wikipedia.org/wiki/Roman_roads) では8尺約2.37 m、12尺の例、場所で異なる幅|換算約2.37 m と約2.5 m の違いは資料の丸め。下限と実際の舗装幅は別。設計した直線部4.20 mは設計値（ours）|
|石の形|[舗装の構造](https://en.wikipedia.org/wiki/Roman_roads) に地元の石材、多角形の火山岩・方形石の例|不規則な多角形を分割して角を落とした。基準間隔0.527 × 0.610 m、縁石0.258 × 0.783 mは ours|
|里程標|[碑文目録 2283](https://romaninscriptionsofbritain.org/inscriptions/2283) は直径0.406 m、地上高1.626 mの円柱。採用の読みは M P LIII、展開は milia passuum LIII、53ローママイル。末尾を4画とする異読もある|採用の読みを自作の線で2段に配置。字高0.117 mと行割りは ours。英国出土の距離表記を比較用に使う。背景と実際の起点の一致を示さない|
|天幕|[織り幅と支柱の記述](https://biblehub.com/topical/t/tent.htm) は黒いやぎ毛の布幅約3/4ヤード（0.6858 m）、支柱3組9本の例。[天幕の構造](https://www.internationalstandardbible.com/T/tent.html) と [補強・垂れ幕](https://www.biblegateway.com/resources/encyclopedia-of-the-bible/Tent) も照合|布6幅の平面投影4.1148 m、全長6.4 m、棟の基準高2.413 mは ours。垂れ、縫い代、縮みは布の必要尺に換算していない。後代の比較例を含む|
|その他の道と物品|[設計寸法と計測](lanes.csv)、[座標](feet.csv)|元の地形を整える範囲は荒れ野1.64、峠1.94、川辺2.50、雪道2.16 m。新しい踏み跡の幅は profiles.csv に記載。衣服、乗り物、集落、祭壇、井戸、墓、地勢の縮尺、天幕の配置と色、光を含め表で明記していない数値はすべて ours|

## 部品の出所

|内容|参照先と利用範囲|
|---|---|
|地形|[terrain-v1](https://github.com/clarityframework/bible-props/tree/6f7909c349d02d09f772806fcd50a27f7dd01158/terrain-v1) の `landforms.py` を複製。解析的な地勢・乱数場を遠景と近景の凹凸に使用。道の勾配、岩、水面、切通しは独自実装|
|草と木|[plants-v2](https://github.com/proofgauge/terramesh/tree/d4d0eec3cedfca96a0a1b6f4753752426c43dd4e/plants-v2/src) の mesh、foliage、trees、herbs、plant の静止形状部分を `botany` に複製。新規の `sprig.cpp` から呼び出し、位置、縮尺、材質、色の明暗を変換。静的な遠景用モデルを共有する|
|幾何と光|同じプロジェクトの自作処理 [室内](https://github.com/clarityframework/bible-props/tree/77e1fed3d2b98ec3a10a8ba947aa7d23cccd22e9/last-night-v1) の GLB、計測、描画、[市街](https://github.com/clarityframework/bible-props/tree/4a074682b701fdf6e80a2fd08b445fb9dcbfe27e/jerusalem-street-1c-v1) の戸口をもとに調整。ほかの形はコードから新規生成。複製した各部は元の権利条件を継承。この一式について別途の再配布許諾は付けていない|
|目視比較|[先行作例](https://github.com/clarityframework/bible-props/tree/3c2035ed574aad1b4cf810d1ce3cada27e64e806/constantinople/cell/views) と博物館の [丘](https://www.metmuseum.org/art/collection/search/726479)、[石の門](https://www.metmuseum.org/art/collection/search/287011)、[門外](https://www.metmuseum.org/art/collection/search/287036)。[公開条件](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) に基づく CC0 の写真を比較のみに使用。地面の奥行きと石の輪郭を観察|
|実行環境|NumPy・SciPy（BSD 系）、Pillow（HPND）、Embree（Apache-2.0）、コンパイラ、Blender、glTF Validator。実行環境でのみ使用し、ライブラリや実行ファイルは同梱しない|
