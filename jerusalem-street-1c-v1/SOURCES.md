# 寸法と資料

照合日 2026-12-27。古い市街地を比較するための復元案。発掘平面の実測復原ではない。画像・形状・色の変化・凹凸はコードから作成した。外部の写真やモデルをファイルに含めていない。

## 確認した数値

|資料、参照範囲|数字、使い方、条件|
|---|---|
|[城門と接続面](https://github.com/clarityframework/bible-props/tree/bda2b02f3819c02a1654e8357d9ecf969e437402) の説明、GLB、色画像|同一プロジェクトの基準。外から見て開口中心 X=0、地面 Z=0、外が +Y。壁の幅25.32 m、基本厚4.50 m、最高10.13 m、門の幅4.20 m、高さ5.66 m。外側に張り出す石、門枠の奥行きを含む。門枠の範囲は Y が約 −4.85～0.566 m。形は寸法から新規生成。元データの再配布権は追加しない|
|同じ基準の色画像 Stone / Arch / Road / Curtain|縮小して求めた代表 sRGB は順に (185,169,147)、(184,166,142)、(170,155,127)、(184,174,156)。`stone.SURF` の基準色。表面の模様は別途手続き生成。照明や色管理で表示値は変わる|
|[城壁と門の寸法表](https://github.com/clarityframework/bible-props/blob/3e5f7c58a73e2cc7b18207d894e499ba700982c3/orders/02_town_wall_and_gate.md)|同一プロジェクトの比較用寸法。門の通路4.20 mの記載も照合。異なる時代の比較値を家の実測値には用いていない|
|[部屋の作例](https://github.com/clarityframework/bible-props/tree/3c2035ed574aad1b4cf810d1ce3cada27e64e806/constantinople/cell/views)|同一プロジェクトの目視比較用。戸口の暗部、石の面取り、木材の経年差を観察。データ不使用|
|[市街と石の門](https://www.metmuseum.org/art/collection/search/287012)、[石のアーチ](https://www.metmuseum.org/art/collection/search/287011)、[門外の樹形](https://www.metmuseum.org/art/collection/search/287036)、[遠景](https://www.metmuseum.org/art/collection/search/726479)|[美術館の公開方針](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) の対象、Public Domain、CC0。近代に撮られた写真。石の重なり、樹木と丘の見え方を並べて観察。時代の異なる建造物は再現せず、画素や図面を使用していない|
|[建築の基礎コード](https://github.com/clarityframework/bible-props/tree/748adb7ade7efec0fe53b432157150d0d68728dc/builder-v1)、[素材と反射の実装](https://github.com/clarityframework/bible-props/tree/a1d90eda900e4702d1d009fecf4448c7f1898f6a/ot-places-v1)|同一プロジェクトで作った自作コード。メッシュ、石、GLB、CPU描画と物差し人形を調整。このディレクトリ単体で動く|

## 指定値と設計値

|部位|基準|今回の設計値（ours）|
|---|---|---|
|大通り、小道|4～8 m、2～3 m|舗装帯5.733 m、2.474 m。両側の壁面を不規則に後退。壁間は [実測表](checks.csv) の width_min～width_max。戸口の小物、はしご、縁石までの有効幅とは異なる|
|戸と尺度|戸高約1.8～2 m、尺度1.70 m|左右の石幅各0.212 m、奥行き0.364 m、上枠高0.207 m、敷居の上面0.044 m。`clear_h` は上枠下面まで。窓幅は原則0.45～0.791 m。人物の足元は地面三角形の中心点で採高|
|道路|20 m を見通せること|中央を Y=−45 から −25 まで検査。敷石は Y=−94 から −4.85。車輪跡中心間1.442 m、沈み量0.033 m、両脇の溝幅約0.17 m。敷石の目地と溝は形状で加工|
|朝・正午・夕・夜|北緯31.8度、春、朝8時の高度28度|春の代表日として赤緯約5度を想定。正午の高度は90−31.8＋5=63.2度。朝・昼・夕・満月の高度は28、63.2、5.8、53度、方位角は北から時計回りに111、180、279、136度。街路に対して北は +Y から時計回り24度。時刻ごとの演出用代表値で、特定日の暦計算は行わない|
|屋根、丘、門外|低い囲い、畑、道標|囲い高0.381～0.696 m。奥の大きな石台は位置を示す略形。畑、樹木、道標、土の道、丘の高低は設計値|

ここに書いた値と接続面以外の形、個数、位置、仕上げ、材質、光量、色調はすべて ours。反射率や考古年代について物理計測と同等の精度は想定していない。
