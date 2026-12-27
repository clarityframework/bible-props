# ガリラヤの住まいと生業

最初に preview/village.zip を展開し、blind.html をブラウザで開く。4種類の場所を名前の出ない8枚で答える。順序は開くごとに変わり、全問の後に点数と間違えた組が出る。通信も記録も行わない。答え合わせの後は views にある次の絵を参照。

| 絵 | models のファイル | 見どころ |
|---|---|---|
| a1〜5 | basalt.glb | 玄武岩の住宅、中庭、井戸の手と綱、飼い葉桶、門の灯 |
| b1〜3 | chalk.glb | 石灰岩の住宅、舗装路、土屋根と補修用の葦 |
| c1〜6 | farm.glb | 段畑、道と石・茨・実りの違い、踏み槽、磨り石、ぶどうと塔、油搾り |
| d1〜3 | fold.glb | 一つの木戸、脱穀する丘、夕闇の囲い |
| e1〜5 | quay.glb | 岸壁、舟側からの眺め、塩と魚、網目、夜の桟橋 |
| f1〜5 | hall.glb | 柱列、腰掛けと壁画、浮彫、座る人、夜の室内 |

## 立体を使う

各 GLB は独立した場面。Blender のファイル → インポート → glTF 2.0 で一つ開く。遠景まで含むので対象を選んでテンキーの小数点で寄る。切り取り範囲は遠端を 6000 m 以上にする。1単位は1 m。作図座標は東・北・上、GLB は東・上・南。画像と頂点色を併用。照明とカメラは撮影側で替えられるよう別にした。lamps の JSON は作図座標の灯芯位置、src/shoot.py にカメラがある。

屋根は Repair_panel で始まる土と葦をまとめて外せる。Spare_reeds はその上の補修材。梁 Palm_joist は残す。Scale_170 は寸法見本。Draw_170 と Seated_170 は綱と座面との位置関係を示す静止姿勢。

## 検査と根拠

- 資料.md に遺跡の図、数値と想像した部分を分けた。船着き場の外幅は1.813 m。会堂は小規模な発掘例を選んだ。
- passage.csv は GLB を読み直し、身長1.70 m の通過を41区間、幅0.50〜0.73 m で調べた。Scale_170 を外し、足元の小段差を越えた高さから上に75,225本、障害物との交差0本。外階段は全段を両方の家で検査。reach.csv は座面高44.74 cm、床と足の差0.5 mm、両手の中心と綱のずれ0.001 mm 未満、井戸口の頂点と桶の半径の余裕12.6 cm 以上。
- geometry.csv は6点とも遠景と共通の格子。全頂点と三角形の並びを照合し、位置差0 m。最大12,052,444バイト。形式検査のエラー・警告とも0。
- lights は同じ視点の朝0、昼1、夕2、夜3。light.csv は明度の5〜95百分位と両端の比率。全24枚で幅30以上、4未満は多くても0.002%、253超は0%。階段にかかる枝と道に出る灯を移し、綱に隠れていた手、柱による見切れ、槽と石の形を寄りで再確認した。

## 再作成

Linux、Python 3.12、C++17、OpenMP、Embree 4 の開発用ヘッダと libembree4.so.4、Node.js と npm を使う。Debian 13 なら libembree-dev と g++ を用意する。このフォルダで次を実行。すでにある GLB の試写だけなら surface.py と build.py を省ける。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export PYTHONPATH=.:src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
python src/surface.py
python build.py
sh compile.sh
python src/shoot.py a1 f2
python -c 'from shoot import batch; batch(w=1280,aa=3,ao=10)'
python check.py
npm install --no-save --package-lock=false gltf-validator@2.0.0-dev.3.10
node validate.cjs
```

試写は work/draft、全27枚は work/gallery。check.py は生成時の地形と照合し、比較用24枚を作り、表と ZIP を更新する。文字や資料を直した場合も ZIP を更新する。

## 弱い順

1. 初見の第三者の正答率は未測定。特に会堂は柱のある住宅との取り違えを記録したい。
2. 街区や屋根の高さ、槽の使用法、塔と作物の配置には想像を含む。発掘の平面と断面を完全には復元していない。
3. 通過は指定の帯、汲む・座るは一姿勢での検査。体の動き全体や綱のたわみは検査していない。
4. 樹冠、家畜と人は中距離向け。水面は固定した起伏で、対岸の細部、室内の反射と波の映り込みは簡略化した。
