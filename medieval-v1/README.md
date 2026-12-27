# 中世西欧の建築を組む

15組の独立した舞台です。GLB だけで形、色、法線を読み込めます。単位は m。Blender で「ファイル → インポート → glTF 2.0」から glb/ の1つを開き、マテリアルプレビューを選びます。すべて原点付近に建つので複数を同じ場面に置くときは移動してください。地面は作品内にあり、景色の外周には端があります。

| GLB の名前 | 見どころ |
|---|---|
| cloister | 門、回廊、井戸、薬草床 |
| scriptorium / refectory / dormitory | 写字室、食堂、共同寝室。外部付きの別棟 |
| parish / romanesque / gothic | 村の教会、1100年頃の円形アーチ、1250年頃の尖頭アーチ |
| construction | 木の足場、踏み車と滑車、吊り石、小屋と工具 |
| lane / market / bridge | 路地、露店の立つ広場、石橋・城壁・門 |
| farm / merchant / ward / school | 農家、秤と反物のある商家、病室、蝋板のある教室 |

## 見比べる

preview/medieval-v1.zip をすべて展開し、最初に compare.html を開くと、教会の名前を伏せて内観か外観を左右ランダムに比較できます。通信や回答の保存はありません。gallery は一般図、detail は接写6点、scale は身長1.70 mの人形入りです。比較した後の照合用に、丸い教会の外と中は u4 と k6、尖った教会の外は h8、内観の昼は light/p3 です。light の3点は同じ視点の昼、冬の朝、燭光の夜です。

## 作り直す

以下はこのディレクトリに移動して実行します。Python 3.13.5、NumPy 2.5.5、SciPy 1.18.1、Pillow 13、Linux x86-64 で確認しました。環境の導入後はオフラインで完結します。

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install numpy scipy pillow
python build.py church --where europe --when 1100 --seed 33 --geometry --folder tests/one
python build.py church --where europe --when 1250 --geometry --folder tests/two
python audit.py --full
```

GLB のみならここまでで十分です。画像には Embree 4 の開発用ヘッダーと共有ライブラリ、C++17、OpenMP、make が必要です。既存の出力先に同名の GLB がある場合は上書きせず停止します。再生成は新しいフォルダで行ってください。

```sh
make
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
python build.py all
python audit.py --full --folder out
python review.py
python showcase.py
```

初回の全件生成では out/ に glb、json、画像を保存します。個別には `python build.py market --seed 14 --folder tests/m14`。quick view 用の `--lod far` は面取りと細部が減ります。GLB 比較用の原版は near です。直し方.md、SOURCES.md、検査.md、弱い所.md も参照してください。

## 画面を合わせる

JSON の cameras は視点、注視点、水平画角（度）、照明設定です。生成時は Z が上で +Y が奥。GLB 内の座標は (x,z,−y)。glb/ と同名の JSON に画像ごとの描画秒、灯の位置、戸の中心・向き・幅・高さ、段、部材の接合高さを記録しています。GLB は形状と素材を運ぶ形式で、光やカメラは別です。色ガラスは透過拡張を使うため閲覧側で色が変わります。床への色光は付属の描画器が実際に窓を通る光線を追って計算します。照明や影の画像は素材に焼き込んでいません。
