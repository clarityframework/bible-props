# 石敷きの庭と戸口

1世紀エルサレムの建築語彙を使った仮想の役所です。**総督の家の本当の形は分かっていません。** 記録のある石の仕上げを手掛かりに、内外を一つのしきいで区切る構成にしました。実在遺構の平面復元ではありません。

## モデルを開く

1. Blender の「ファイル → インポート → glTF 2.0」で assets/court.glb を開きます。単位はメートルです。材質プレビューで石の色と凹凸を確認できます。assets/maps の PNG は GLB にも入っています。
2. アニメーション Open は0秒で両扉が閉じ、3秒で庭から見て左が86度、右が76度まで内側へ開きます。24 fps なら72コマの間隔です。読み込み時の開始フレームはソフトの設定に従います。手動で開く場合はアニメーションを外してから、Door.Left と Door.Right を各部のローカル上軸で回してください。回転中心は戸の軸です。
3. 形状は26個の名前付き部品です。Threshold は低い一段のしきい、Bema.Steps と Bema.Chair は三段の台と椅子、Chamber は室内、OneSide は片側の庇と腰掛け、Plaza は敷石と側溝です。人物は入っていません。
4. assets/places.json の60点は両足の間の床面です。xyz_m は制作時の Z 上向きで、+Y が戸から奥へ、庭は Y 負側。gltf_m は同じ位置の Y 上向き (x,z,−y) です。yaw_from_y_deg は +Y を向く人を +Z のまわりに回す角度です。中央と段前に通路が残ります。
5. assets/layout.json の shots と details はカメラ位置、注視点、水平画角（度）です。sun は地表から太陽へ向く単位ベクトルで、時刻ごとの光とカメラは再描画時に設定します。

## 絵を選ぶ

preview/governor-court-1c-v1.zip を展開します。0645、1200、1700 の各組に、低い横位置 sill、室内から外を見る room、戸の正面 closed と open、庭の全景 courtyard、目の高さから見る chair があります。near は鉄輪、石縁、鉢、雨溝、椅子の接写です。scale は比較用の身長1.70 mの人形です。昼と夕方に同じ開口を通る光を比較できます。

## 作り直す

このフォルダで実行します。動作確認は Linux、Python 3.13.5、NumPy 2.5.5、SciPy 1.18.1、Pillow 13.0.0、検査に bpy 5.3.1。依存関係の導入後にネット接続は必要ありません。

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install numpy scipy pillow bpy==5.3.1
python build.py --folder tests/new
python audit.py
```

書き出し済み GLB を保護するため、同じ出力名では停止します。audit.py は assets の GLB と JSON を読み戻します。別フォルダは `python -c "from audit import audit; audit('tests/new')"` で検査できます。

描画には C++17、OpenMP、Embree 4 の共有ライブラリと開発用ヘッダー、make を使います。

```sh
make
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
python render.py --draft --folder tests/view
python render.py
python scale.py
python gallery.py
```

全景と寄りは横1920×1080です。秒数は reports/seconds.json と assets/layout.json、寸法と根拠は SOURCES.md、検査と限界は検査.md と弱い所.md、調整は直し方.md にあります。
