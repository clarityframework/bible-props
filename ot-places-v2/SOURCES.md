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
- 幕屋の後部の布は余りを斜めに外へ返した。刺繍のある第一層の折り返しには離れを設けた。上掛けの折り方は従来通り。布の自重や風は静止形に含めていない。
- 祭壇の網は天端、壁は台座込みの端面、覆いは折り目に沿った折線で測る。横断長は各裁断片の全断面から最も誤差の大きいもの、幅は中央線を記録した。

## 今回追加した部分

|対象|根拠・利用範囲|造形上の判断|
|---|---|---|
|既存形状・比較用出力|[既存の6場面と生成コード](https://github.com/clarityframework/bible-props/tree/a1d90eda900e4702d1d009fecf4448c7f1898f6a/ot-places-v1)。同一プロジェクト内で再利用。新たな第三者向け許諾の付与なし|変更前の GLB のハッシュも同じ版の checks.csv から採録。比較画は両方とも再描画|
|双牛・台座|上記スサの建築資料の範囲。畜体・巻毛・角・ひづめは断面曲線から自作|前室の梁にも横臥像の背が接するよう向きと座面を選んだ。梁下面の19.445 mと19.471 mは既存模型に合わせたもの|
|翼・垂れ幕・牛の向き|[Ex 25.20](https://ebible.org/eng-web/EXO25.htm)、[26.1,31](https://ebible.org/eng-web/EXO26.htm)、[1 Kgs 7.25](https://ebible.org/eng-web/1KI07.htm)。上記公有訳から関係を確認|顔の向き、翼、色糸、三頭ずつの方向を参照。ひざをつく姿、羽の段数、刺繍の繰り返しと布の折り返しは試案。模型では +X が北、+Y が西|
|釉薬の凹凸|上記 322585 の CC0 画像を比較に使用。図や画素は取り込まず輪郭から自作|竜を左右の壁に加えた位置と体色は推定。壁と獣を同じ格子で曲げ、目地を経由する|
|壁面の語|[銘文表](inscriptions.csv) の各語の Egyptian 項。辞書の本文は [CC BY-SA 等](https://en.wiktionary.org/wiki/Wiktionary:Copyrights)。語彙・記号番号・転写の事実を照合。本文、例文、図版、フォントの転用なし|文脈を伴わない古代語を2語ずつ配置。字形はコードの曲線と直線で描いた略形。転写は子音を中心とした慣例で古代の発音を再現したものではない。多義語は表に1つの読みを選んだ|
