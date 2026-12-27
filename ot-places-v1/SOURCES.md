# 出典と解釈

確認日 2026-12-27。数値と史料で確認できる箇所を区別した。[寸法表](dimensions.csv)の Ex は出エジプト記、1 Kgs は列王記上。寸法表と下表に由来を示していない値はすべて ours。地形の圧縮、遠景、建物間隔、色、目地、照明、樹木、細部の造形もこれに含む。外部の画像、書体、図面、地図、模型は取り込んでいない。

|対象|参照した箇所|利用条件と使い方|
|---|---|---|
|幕屋の道具と祭壇|[Ex 25](https://ebible.org/eng-web/EXO25.htm) 10–40、[27](https://ebible.org/eng-web/EXO27.htm) 1–8、[30](https://ebible.org/eng-web/EXO30.htm) 1–5・17–21、[37](https://ebible.org/eng-web/EXO37.htm)、[38](https://ebible.org/eng-web/EXO38.htm) 1–8|[WEB Classic 公有](https://ebible.org/eng-web/copyright.htm)。寸法と材質の指定を抽出。灯台高、洗い盤の径と高さは ours|
|布、柱、壁|[Ex 26](https://ebible.org/eng-web/EXO26.htm)、[27](https://ebible.org/eng-web/EXO27.htm) 9–19、[36](https://ebible.org/eng-web/EXO36.htm) 8–38、[38](https://ebible.org/eng-web/EXO38.htm) 9–20|同上。外側二枚は赤い雄羊革と種類に諸説のある皮。後者は動物種未指定。10枚の亜麻は5＋5、11枚の山羊毛は入口の一幅を二つ折りにして6＋5。角の折り、紋、継ぎ目、留め具の大きさは ours|
|神殿|[1 Kgs 6](https://ebible.org/eng-web/1KI06.htm) 2–10・15–36、[7](https://ebible.org/eng-web/1KI07.htm) 13–51|同上。玄関、脇室、柱、鋳物、車輪をキュビトで構成。大水盤は口径10と周囲30を同じ真円の同じ高さで両立できない。ここでは胴を半径15/π、口縁を半径5とした。縁厚の一手幅を1/6と仮定。容量は未検証|
|建物の基礎コード|[builder-v1](https://github.com/clarityframework/bible-props/tree/748adb7ade7efec0fe53b432157150d0d68728dc/builder-v1)|同一プロジェクトからの指定再利用。形状、石材、書き出し、CPU描画をこのディレクトリに分離して調整。金属材質と反射を追加|
|起伏|[terrain-v1](https://github.com/clarityframework/bible-props/tree/6f7909c349d02d09f772806fcd50a27f7dd01158/terrain-v1)|同一プロジェクトからの指定再利用。`landforms.py` の標高関数。敷地を水平にし、地域別に高さを縮小。スサの遠景は平野の代用。両コードの第三者向け許諾はここで追加していない|
|エジプト|[考古学資料 14400](https://www.gutenberg.org/ebooks/14400) 第1章の倉・日干し煉瓦、第2章の柱。[壁画資料 544641](https://www.metmuseum.org/art/collection/search/544641)|公有の旧刊の形態記述と、[公開画像の扱い](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access)で CC0 の比較資料。建材の見え方を観察。倉の混合比、広間の柱数と年代差の表し方は ours|
|バビロン|[発掘資料 71398](https://www.gutenberg.org/ebooks/71398) Babil の舗石銘、門の図26、行列路。[獅子パネル 322585](https://www.metmuseum.org/art/collection/search/322585)|公有の旧刊と上記 CC0 の比較資料。横向きの牛、獅子、釉薬、目地を観察。段数・彩色・宮殿との距離は ours。空の庭の所在地と実像は**はっきり分かっていない**ので置いていない|
|スサ|[Iranica III](https://www.iranicaonline.org/articles/susa-iii-the-achaemenid-period/) Apadana、[DSf](https://www.livius.org/sources/content/achaemenid-royal-inscriptions/dsf/) 第2段|事実と古代の称号のみを参照。現代の解説、訳、写真は不使用。一辺58 mの広間、中央6×6本、三方の各2×6本、約20 mの高さが根拠。柱頂を20 mに取り、梁と屋根はその上。隅棟、玉座、色帯は ours|
|短い銘文|[原文・読み・位置](inscriptions.csv)|古代の記号列。百科事典は CC BY-SA の解説を参照して表記を照合。現代の文や図を転用せず、線・楔・輪を手続き的に配置した。遺物の複写やその壁からの出土を意味しない|

## 模型の読み方

- 幕屋は入口を東とし、内部へ向かって右が北。北に机、南に灯台を置いた。金張りの木材は見える金の面で表現。幅10の室に対して背面の8枚は計12となるので、隅材を両端に張り出した。板厚0.2、台座高0.38、ほぞ幅0.27は試作寸法。裏面の板も二ほぞとした。
- 本殿の60×20×30を内法、奥の20を間仕切りの中心から数えた。脇室幅は床材の公称幅。祭具、階段、配管、不可視の木芯などの完全な施工図は含まない。水盤の下の牛の高さは別。鋳物の丸みには多角形の誤差がある。
- 幕屋の後部の布は余りを斜めに外へ返した。折り重なりの二面は一部同じ位置になる。布の自重や風は静止形に含めていない。
- 祭壇の網は天端、壁は台座込みの端面、覆いは折り目に沿った折線で測る。横断長は各裁断片の全断面から最も誤差の大きいもの、幅は中央線を記録した。
