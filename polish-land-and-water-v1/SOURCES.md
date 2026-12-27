# 材料、処理と条件

[入力一覧](使った部品.csv) に枝と版を固定。既存部品には権利者の複製、改変、再組込の許諾がある。新しい部分は [MIT](LICENSE)。個別許諾の部品は CC0 には変更しない。

|入力|利用と変更|
|---|---|
|[terrain-v1](https://github.com/clarityframework/bible-props/tree/6f7909c349d02d09f772806fcd50a27f7dd01158/terrain-v1)|個別許諾。地表の座標・色を読んで近くで補間。元の水面と比較画像も使用。歩行位置の平坦化、周囲の斜面・岸の起伏、遠い格子の間引き、法線再計算。模式地で実在位置の標高には対応しない|
|[mountains-rocks-v1](https://github.com/clarityframework/bible-props/tree/4a052697a7a91cac43fb730f9502e52fd44b1ff4/mountains-rocks-v1)|個別許諾。元の6面単位で石を分け、玄武岩と白亜質の石の形・接線・色と法線画像を再配置。縮小と埋込みを実施|
|[olive-grove-v4](https://github.com/proofgauge/terramesh/tree/e41f8863e3778bf11b9788e8c8617ffaf5c170ab/olive-grove-v4)|MIT。Olive 06 の構造、枝、葉とローカル変換を取り込み。裏の銀色の面は省き、表を両面化。全体の大きさと原点を変更|
|[sky-v1](https://github.com/proofgauge/terramesh/tree/d1c468f5a6f81ccda2272af3501394eb0fc01294)|個別許諾。昼光の計算から光源方向・直達光・散乱光と線形の全天画像を生成。東、北、上の順に変換。太陽の高度が正であることを実行時に検査。星の画像・星表は含めない|
|[weather-events-v2](https://github.com/proofgauge/terramesh/tree/bca633a7b28b0efbe9af067188c6a71cae186364/weather-events-v2)|MIT。Field の Lake / River の波数、振幅、角周波数、位相を各19組使った。Swell の合成波と流れに合わせた位相を浅い水面の法線に変更|
|[air-and-light-v1](https://github.com/proofgauge/propmesh/tree/f114afb1cb42be247ac35564344cf2139419e029/air-and-light-v1)|[MIT](rights/air.txt)。air.cpp の低い層の密度積分を湖の水面基準で使った。室内から屋外へ距離と高さ、濃度ゆらぎを変更|
|[speaking-body-v1](https://github.com/proofgauge/morphstage/tree/8d6cffeb9ffb809e0a759cc5e94bc15c9e61a27e/speaking-body-v1)|MIT。tell の72番の姿勢と生成関数から手と靴を含む体・髪・上衣を取り出した。色と裾を調整。立つ人にのみ使用|
|[polish-nicaea-v1](https://github.com/clarityframework/bible-props/tree/f84175280c9ea024e645d3b4587e1aa61642244c/polish-nicaea-v1)|MIT。上記人物の抽出処理と数表、GLB入出力、光線生成、測定と比較ページを屋外用に変更。光線の処理が由来する [元の通知](rights/lake.txt) を保持|
|[The Met Open Access](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access)・[287924](https://www.metmuseum.org/art/collection/search/287924)・[287638](https://www.metmuseum.org/art/collection/search/287638)・[268659](https://www.metmuseum.org/art/collection/search/268659)・[283148](https://www.metmuseum.org/art/collection/search/283148)|各所蔵記録の isPublicDomain が真の CC0 写真。浜の岩と水際、川岸と木の群れ、斜面の石、霞による対岸の明るさを比較した。写真は別の場所。画素、色表、形を転用していない|
|Python 3.12、NumPy、SciPy、Pillow、Embree 4|PSF、BSD-3-Clause、BSD-3-Clause、HPND、Apache-2.0。計算、光線追跡、書き出し|
|g++、GNU OpenMP、FFmpeg、x264、ImageMagick、glTF Validator|GPLv3+、ランタイムには GCC 例外あり。libx264 有効の FFmpeg は GPL、x264 は GPLv2+。並置は ImageMagick License。検査は Apache-2.0。実行形式は同梱しない|
|入力側の Astronomy Engine 2.1.19、PyERFA 2.0.1.5|MIT、BSD-3-Clause。元の sky-v1 を動かして空を再計算するときだけ必要|

## 既存入力を再抽出する場合

付属の sources があるので通常は不要。ここからは作業コピーで、変数に各入力の README のあるフォルダの絶対パスを入れる。SKY だけは枝のルート。先に SKY で make を実行しておく。

```sh
mkdir -p work sources/figures
python importers/land.py "$TERRAIN" "$ROCKS" "$GROVE"
python importers/light.py "$SKY"
g++ -O2 -I"$WEATHER/src" importers/wind.cpp -o work/wind
work/wind > sources/waves.txt
g++ -O3 -shared -fPIC -I"$SPEECH/src" importers/talk.cpp -o work/talk.so
python importers/talk.py "$SPEECH"
```

元の表に記した版の専用変換。別版では素材名、軸、地形格子の行数、テクスチャ番号、関節配列を先に照合する。空の例は日照条件を揃えるための仮の日付。特定の日の気象を主張しない。
