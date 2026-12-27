# 場所と道具を同じ座標で組む

[比較帳 ZIP](preview/scene-integration-v1.zip) を展開し、index.html を開くと、20場面の一覧と大きな6枚を見られます。sheet.jpg は1枚の一覧です。灰色の人形は身長1.70 mの物差しです。

[座標と接続](規約.md) ｜ [問題と対策](問題.md) ｜ [部品を足す](直し方.md) ｜ [出典と使用条件](資料.md) ｜ [ライセンス](LICENSE)

## 最初の1枚

このフォルダで実行します。元の部品は同梱していません。[資料](資料.md) の版を手元に用意し、各部品のフォルダを store/ に並べてください。フォルダへのリンクでも使えます。入力側のファイルは編集しません。インターネット、認証、GPUは不要です。

```text
store/
  jerusalem-1c-v2/models/gate.glb
  last-night-v1/assets/upper.glb
  galilee-village-v1/models/basalt.glb
  daily-places-v1/assets/judea/market.glb
  seven-century-rest-v1/models/study.glb
  modern-places-v1/models/classroom.glb
  household-v2/near/04.glb
  writing-v1/assets/codex.glb
  materials-v2/materials/__init__.py
```

環境は Linux 64 bit、Python 3.13、NumPy 2.5.5、SciPy 1.18.1、Pillow 13.0.0、C++17、OpenMP、Embree 4（ヘッダと libembree4.so.4）、make。既存の環境かローカルのパッケージを使います。Python のバイトコードの出力を切り、材料は work/ 内に生成します。

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
make
python run.py store 01 --width 960 --aa 2 --ao 4 --output work/first
```

01 は市門と荷。必要な入力は gate.glb、near/04.glb、near/32.glb の3ファイルだけです。work/first/01.jpg と、座標・物の親・人形・光・部品名を記録した 01.json ができます。次は全体の検査です。

```sh
PYTHONPATH=store/materials-v2 python bake.py work
python run.py store
python verify.py store
python glbout.py store 20 work/dining.glb
```

glbout.py は任意の1場面を編集用の静止GLBに書き出します。出力先は新しい名前を使います。独立ノードと撮影位置が入り、灯と太陽は scene.extras の作図座標で渡します。照明、露出、表示色は再生環境で設定してください。形式の再検査にはローカルの Node.js と gltf-validator 2.0.0-dev.3.10 で `node validate.cjs work/dining.glb` を実行します。

- [scenes.csv](scenes.csv) の各行が場面。場所、道具、人形、視点、光を指定します。01 02 のように番号を並べれば、その行だけ組みます。--only-test は描画を省いて接触を確認する用途です。既存の表を置き換えるため、単独試験は --output で別ディレクトリを使います。場面20の出力先には先に bake.py で素材を作ります。
- [adapters.csv](adapters.csv) が元のファイルと座標補正の対応表。1行で部品を登録できます。全件の読み込み試験には表の71ファイル、20場面だけなら [使用した39ファイル](reports/inputs.csv) と材料生成コードを用意します。
- 画像は横1920、3サンプル、遮蔽8方向が標準。ZIPを作り直すには全件実行後に次を実行します。既存の比較帳を更新します。

```sh
python run.py store 03 04 08 10 14 17 --output work/detail --aa 6 --ao 12
python album.py
```

## 結果

- 20場面、19の場所ファイル、23体、追加44点。2階と1階には同じ建物を再利用。GLB は39ファイルを各1回だけ読みました。別途、素材の第2版でオークを焼き、食卓に加えています。
- 足裏、座面、小物の支持は計95か所。1万分の1 mの食い込みを検出する対照試験も実施。最大支持誤差0.001529 mm。浮き・交差は検査対象で0件。戸口6か所に各3位置、計18位置で人形を通せました。個別の結果は [支持](reports/contacts.csv) と [戸口](reports/door.csv) にあります。
- CPU 4コア相当で読み込みと組み立ては最長0.803秒。画像作成は別計測で標準20枚に計102.817秒。追加登録試験では小かご1行の保存・再読込・組み立てに0.39秒。人が寸法や置き場所を決める時間は含みません。[場面別](reports/scenes.csv) ・ [6枚の描画](reports/detail.csv)
- 20場面を静止GLBに書き、三角形数と全体寸法を読み戻して照合。形式検査のエラー・警告0。[記録](reports/roundtrip.csv)。位置と外形を保つため複製形状は展開し、最大31.52 MBになりました。

## まだ弱い所

1. 対象は静止時の部品間の接続です。すでに一体で届いた形の内部、人体模型の関節同士、完全に密閉された形の中への包含、歩く途中の干渉は保証していません。
2. 目安の高さと置き場所は人が決めます。支持点が1か所でも検出できるため、荷の安定性や全ての脚への荷重までは判定しません。坂道では左右の足が別の高さになります。
3. 人形は関節のある灰色の形です。距離のある樹木や建物は入力の簡略度が残ります。透明材や鏡面、火の揺れの再現には専用の描画が必要です。
