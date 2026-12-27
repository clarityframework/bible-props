# 石の庭から日没の丘まで

1世紀の町と丘の光、布、人の大きさを組み合わせた六景。見本は [ZIP](preview/polish-good-friday-v1.zip) を展開し、index.html を開く。最初の画面では版名を隠してある。左右を選ぶと6組の後に対応を表示する。絵を押すと縦横2倍に拡大できる。「全3回の絵」には18枚、「動き」には正午と幕の5秒ずつを収録。外部通信、音、記録の保存はない。

|識別子|絵の内容|形と配置|
|---|---|---|
|court|朝の石段と空席。見張りは画面外|[GLB](models/court.glb)・[配置](layouts/court.json)|
|street|窓台の内側から見る兵と列|[GLB](models/street.glb)・[配置](layouts/street.json)|
|noon|暗くなる昼の丘と外套の揺れ|[GLB](models/noon.glb)・[配置](layouts/noon.json)|
|veil|裂けた幕の両側に残る揺れと油の灯|[GLB](models/veil.glb)・[配置](layouts/veil.json)|
|carry|低い光の中で担架を持つ二人と後ろの一人|[GLB](models/carry.glb)・[配置](layouts/carry.json)|
|dusk|日が沈み人が去った丘|[GLB](models/dusk.glb)・[配置](layouts/dusk.json)|

配置と札は1単位1m、Zが上、Xが右、Yが奥。人は正面が−Y、上から見て反時計回りが正の角度。GLBは標準のY上に (x,z,−y) で変換。placement の nodes で組ごとに取り出せる。配置は適用済みで、移動や拡大を重ねるとずれる。GLBには素材、形と布の動きを格納。空、雲、減光、灯の強弱と色調は付属描画器で再現する。camera は横36mm換算。動く場面の lighting は終端を含む毎秒24点の出力用データで、付属描画器は src/views.py の式から同じ値を計算する。

## 使う

描画には Linux、Python 3.12、requirements.txt 記載のライブラリ、G++ の C++17 と OpenMP、Make、Embree 4 のヘッダと共有ライブラリを使う。依存物をあらかじめ用意し、このフォルダで実行する。下の /opt/wheels はローカルのパッケージ置場に読み替える。GLBと見本の閲覧だけなら準備は不要。

```sh
python -m pip install --no-index --find-links /opt/wheels -r requirements.txt
make
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE
python test_parts.py
python src/render.py --width 1280 --samples 6 --ao 9 --out out/round3
```

単独の絵は最後に court 等を指定する。Embree が別の場所なら `make CPPFLAGS=-I/opt/embree/include EMBREE="-L/opt/embree/lib -lembree4"` とし、実行時にもライブラリを参照できるようにする。

```python
import parts
s = parts.load("noon", seconds=3.5)
print(parts.ground(-4.24, -12.283))
s.render("noon", 1280, 4, 7).save("hill.png")
```

同時に使えるのは1プロセス1場面。次の load 後は前の描画状態を再利用しない。ground は札の立ち位置付近で高さ0.181mから下を探す。高い段や上階では使えない。

## 作り直す

以下は同名の生成物を更新する。作業用の写しで行う。形式照合には Node.js と gltf-validator 2.0.0-dev.3.10 を用意する。動画は Bash と libx264 有効の FFmpeg が必要。無圧縮の一時データは合計約1.33GB。

```sh
python src/materials.py
python src/build.py
python cards.py
python test_parts.py
node validate.cjs
python src/build.py --version 1 --root work/v1
python src/build.py --version 2 --root work/v2
python src/render.py --root work/v1 --width 1280 --samples 3 --ao 6 --out out/round1
python src/render.py --root work/v2 --width 1280 --samples 4 --ao 8 --out out/round2
python src/render.py --width 1280 --samples 6 --ao 9 --out out/round3
bash movies.sh noon veil
mkdir -p results
cp out/*.json results/
python pack.py
```

初回と中間の見本は各時点で記録した画像。共通処理の修正もあるため、旧版指定は当時の構成を再現するもので、同じバイト列は保証しない。最終版の形と配置は再生成時に一致した。

[検査の記録と限界](検査.md)　[30点の比較](比較.md)　[資料と道具の条件](資料.md)　[直し方](直し方.md)　[MIT](LICENSE)
