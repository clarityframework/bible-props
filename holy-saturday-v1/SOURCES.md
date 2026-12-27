# 記述と設計の区別

2026-12-27 照合。節の記号は出典の位置を示します。本文や既存図版は含みません。

|対象|聖書にあること|慣習・物の比較|今回決めた形（ours）|
|---|---|---|---|
|店じまい|Lk 23.54、56。安息日の始まりと休息|[安息日前の灯](https://www.sefaria.org/Mishnah_Shabbat.2.7) は後に成文化された伝承|店の数、木戸、布を巻く位置、各窓の灯。全ての店に灯を置いたことは史料の記述ではない|
|部屋|Jn 20.19 の閉じた戸は翌日の夕方の記述|油灯と食器は下記の比較例。木戸の棒は閉鎖方法の一案|より早い時刻の同じ戸、二つの空席、食べていないパンを配置。食事と部屋の特定は推定|
|墓|Mt 27.60、62–66。石で閉じ、封をし、番を置いた|岩窟墓の円盤形は一般例としては少数。[閉塞石の考古資料](https://www.biblicalarchaeology.org/?p=38338)|先行形に合わせた円盤。開けるとひもがずれて痕跡が残るように両端を岩に留め、二重のひもを粘土で固定。印は文字を避けた八弁の幾何形。材質・図柄・火床・交代の席は推定|
|調合台|Lk 23.56 の香料と香油の準備|陶器と布袋は容器の例。成分、乳鉢の形式は確定しない|卓の高さ0.814 m、乳棒の角度、3つの袋、樹脂の量と色|
|丘|安息日が過ぎた時刻への言及は Mk 16.1。星数の指定はない|[夜の境目の三つの星](https://www.sefaria.org/Shabbat.35b) は後代の伝承|山並み・方角と空の色、星の配置は見やすさに合わせた設計|

## 合わせた座標

|比較した既存部品|維持した数値・利用方法|
|---|---|
|[庭](https://github.com/clarityframework/bible-props/tree/c019b08122e2d67045c254c68fd499ed741b63ed)|敷居中心を原点、幅0.63 m、高さ1.30 m、円盤の径1.50 m、厚さ0.30 m。庭外観は差し替え用。元の円盤と二重に表示しない|
|[町](https://github.com/clarityframework/bible-props/tree/3015fa16e26cba293f3c229fc776138b58266428/jerusalem-1c-v2)|坂の中心 (−42,−505,−37)、北へ0.104の勾配、歩行点5つ。丘南西 (−140,−255,0)、南東 (140,−255,0)、北東 (140,215,0)。本殿基壇の中心 (−67,0,9.5)。遠景の視点 (612,−497,131)。区画と遠景は代替表示用|
|[室内](https://github.com/clarityframework/bible-props/tree/77e1fed3d2b98ec3a10a8ba947aa7d23cccd22e9/last-night-v1)|shutter の床、壁、戸、窓、腰掛けと左奥の灯を維持。新しい卓のため立ち位置を1つ移動。作図、照明、出力は同じリポジトリ内で先に作成したコードから改訂|

## 形の比較と権利

[油灯 241498](https://www.metmuseum.org/art/collection/search/241498) の長さ10 cm、高さ2.5 cm、[双耳杯 250118](https://www.metmuseum.org/art/collection/search/250118) と [水差し 250112](https://www.metmuseum.org/art/collection/search/250112) の輪郭を比較。[館の公開条件](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) による Public Domain / CC0 の図版だけを見比べ、画像・形状は取り込んでいません。ほかの数値、配置と生成模様は ours。文献は事実確認のみです。

|道具|使用と利用条件|
|---|---|
|Python、NumPy、SciPy|形状と数値検査。PSF License、BSD 3-Clause、BSD 3-Clause|
|Pillow|静止画。MIT-CMU|
|Embree 4、GCC と OpenMP|光線交差と並列描画。Apache-2.0、GPL と GCC Runtime Library Exception|
|glTF Validator、Blender|独立検査に使用。Apache-2.0、GPL。実行ファイルは配布しない|

このフォルダで作った形、生成コード、表の利用条件は LICENSE に記載しました。外の資料や道具の権利は各提供元に残ります。
