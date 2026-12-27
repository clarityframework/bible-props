# 空井戸、高窓、穀倉

[見本](preview/polish-joseph-v1.zip)を展開して index.html を開く。最初の画面は版名を伏せた3組。時代、場所、何をしているかを先に考え、伝わる方か「差がない」を選ぶ。左右と順番は毎回変わる。選択は保存も送信もしない。画像を押すと2倍になる。「全3回の絵」には9枚、「動き」には各5秒の無音動画が2本ある。

|識別子|何が見えるか|形と配置|
|---|---|---|
|well|石縁の内をのぞく人。綱の先まで水のない底|[GLB](models/well.glb)・[表](layouts/well.json)|
|cell|格子から膝に差す光。戸口に背を向ける人|[GLB](models/cell.glb)・[表](layouts/cell.json)|
|yard|麦を升に盛って板を渡す人。丸倉と3人の列|[GLB](models/yard.glb)・[表](layouts/yard.json)|

GLBは単独で開ける。1単位は1m。JSONと関数ではZ上で、正面は−Y。yaw_degは上から反時計回り。GLBは標準のY上で (x,z,−y)。groups は元の各頂点から pivot を引き、scale、回転、position の順で置いた記録。変形と配置は適用済み。bounds_at_0s にノードごとの外接箱の中心と大きさがある。カメラは横36mm換算。sun は光源を向く単位ベクトル。札の stand は人を追加できる空き位置で、腰掛けは使用中。

well と cell のGLBに首を支点とする頭と被り物の動きを収録した。1秒24枚、終点込み121キー。日が陰る様子は表の light_24fps と付属描画器で再現できる。GLB単体の空と明るさは閲覧ソフトに依存する。

## 同じ絵を描く

Linux、Python 3.12、C++17対応のG++、Make、OpenMP、Embree 4 のヘッダーと共有ライブラリを使った。以下はこのフォルダで実行する。パッケージ置場を手元のパスに合わせる。

```sh
python -m pip install --no-index --find-links /opt/wheels -r requirements.txt
make
export OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
python test_parts.py
python test_motion.py
python src/render.py --samples 8 --ao 8 --out out/stills
```

Embree の場所を指定する例は `make CPPFLAGS=-I/opt/embree/include EMBREE="-L/opt/embree/lib -lembree4"`。共有ライブラリを実行時にも参照できるようにする。描画コマンドの末尾に識別子を1つ加えるとその絵だけを描く。Pythonからは次のように使う。1プロセスで有効な場面は最後に読み込んだ1つ。

```python
import parts
scene = parts.load("cell", seconds=2.5)
print(parts.ground(1.189, -.527))
scene.render("cell", 1280, 4, 6).save("out-cell.png")
```

動画には FFmpeg と libx264、形式照合には Node.js と gltf-validator が必要。動画用の中間ファイルには約1.4GBの空きが要る。

```sh
node validate.cjs
bash movies.sh
python pack.py
```

## 元の部品から組み直す

[使った部品](使った部品.csv)の版を手元にそろえる。下の変数はそれぞれ README があるフォルダを指す。WEARは作業用のコピー。ほかの入力も含めて取得や通信を行うコードは入っていない。

```sh
export GRAIN=/opt/sets/joseph-story-v1
export GRANARY=/opt/sets/ot-places-v2
export WEAR=/opt/sets/robe-fit-medieval-ot-v2
export CURVE=/opt/sets/motion-people-v4
make -C "$WEAR" src/contact.so
python -B extract.py
python src/build.py 3 out/rebuild
python src/render.py --root out/rebuild --out out/redrawn --samples 8 --ao 8
python src/surface.py out/rebuild/models/*.glb
python src/freeze.py out/poses --root out/rebuild
python src/surface.py out/poses/*.glb
python src/sweep.py
python src/supports.py
```

最後の sweep は配布済みの models を調べる。1、2回目の描画は対応するコミットのコードを使い、番号も合わせる。[1回目](round1/ちがう所.md) は 4a2928d、[2回目](round2/ちがう所.md) は f938315、[3回目](round3/ちがう所.md) は 076db99。3回目の綱と器の接地を微調整した配布画像には現在のコードを使う。初回、2回目は各画素6標本、近傍の遮蔽7本。

[測定結果と弱い所](検査.md)・[直し方](直し方.md)・[根拠と許諾](資料.md)・[LICENSE](LICENSE)
