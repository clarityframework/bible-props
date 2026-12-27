# 縦の構図

[十二景の比較表](preview/sheet.jpg) で朱枠が採用案。各場面の A–E は異なるカメラ、光、遮り方を持つ。5秒間の動きは文章で指定した。カメラはすべて固定。画像は配置を判断する試写で、形の差し替えに使う値を layouts.json にまとめた。

## 表だけ使う

このフォルダから Python 3 で実行する。標準ライブラリだけで動く。

```sh
python3 read.py 08
python3 read.py 08D
python3 -c 'from read import get; print(get("10")["camera"])'
```

2桁なら採用案、末尾に文字を付けるとその案。全案は layouts.json の layouts 配列。1案ずつの辞書なので、外部の状態を持たずに切り替えられる。札12枚は配置を呼ぶ act。既に立っている人は objects に含む。別人を重ねるための空き位置や座席はない。

|欄|使い方|
|---|---|
|code, scene, selected, reason|案、場面、採否、採用理由。name, aim, subject, motion_5s は題・意図・主役・動き|
|camera|eye_m から look_m へ。axis は正規化した視線。ロールなし。横20.25 mm、縦36 mm、9対16、lens_mm は実焦点距離。eye_height_m は世界の Z、height_over_datum_m は datum_m からの高さ|
|light|toward_sun は光源へ向く単位ベクトル。side_deg は奥が0で右が正。太陽高度は sun_altitude_deg。直射色 key_rgb × key、環境色 fill_rgb。key_to_fill は key を環境色の平均で割った値。線形 RGB。空は backdrop と horizon_rgb、zenith_rgb、cloud|
|objects|id、asset、words、role、layer、is_subject。制作単位は m、右手系、上 +Z、床は0。at_m は原点、yaw_deg は +X を +Y に回す。ローカルで scale、X・Y・Z の順に回転、最後に移動。size_m は拡縮後かつ回転前の外形。箱と柱の dimensions は底面中心からの幅・奥行き・高さ|
|姿と接点|人の原点は足元、正面 +X。上衣で増える分を除いた height_m に合わせる。on は支持物 ID。船の原点は設計喫水線。water_m は静水面の Z。床から水深を引く岸や橋、川床の上に水が来る浅瀬を区別する|
|casters, text_area, view_test|影を作る物の ID、文字用の矩形、可視性の測定。xywh は左上から右下への比率。xywh_px は 640×1138 上の値。文字は矩形からさらに余白を取る。ink は明暗から選んだ文字色の目安|

## 試写を作り直す

検証環境は Linux x86-64、Python 3.12、NumPy 2.3.5、SciPy 1.17.0、Pillow 13.0.0、C++17、OpenMP、GNU make、Embree 4 のヘッダーと共有ライブラリ。表以外はこれらを手元に用意。Noto Serif CJK と Noto Sans CJK の太字を使う。標準と違う場所なら FONT_SERIF と FONT_SANS に各ファイルを指定する。

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
make
python3 render.py work/mini 640 4
python3 verify.py
python3 render.py work/chosen 1280 7 $(python3 -c 'from picks import choices; print(*choices)')
python3 gallery.py
```

必要なら `make EMBREE=-lembree4`。表と形の一致、見え方、札を調べ、work/verify に GLB を生成する。GLB は Y 上で、表の (x,y,z) を (x,z,−y) に変換済み。静止状態の位置検査用なので天窓の散乱、手灯、海面の反射、カメラ、太陽は表と描画コードを使う。CPU、数学ライブラリやコンパイラが違えば末尾のビットや境界画素が異なることがある。

ZIP を展開して one-second.html を開くと、題を見せずに一枚ずつ表示できる。採点は回答終了後に別の人が行う。画面内で人数別に集計し、再読み込みで消える。通信も入力の保存もない。

[変更手順](直し方.md) ・ [検査](検査.md) ・ [制約](弱い所.md) ・ [参照図版](構図の資料.md) ・ [形の出典](資料.md)

## 縦画面の固有値

- 縦は幅の16/9を整数画素に丸める。640×1138、1280×2276、初見用320×569。絵を伸縮して縦に変換する処理なし。
- 06 は beam_base_m から toward_sun の方向へ、beam_width_m を半径とする光の柱を roof_m まで計算。画面内の各視線について最初に当たる物までの光路長を使う。天窓の四周は実体。
- 08 は lamp_m からの距離で減衰する暖色光。lamp_W は描画用の相対係数。物理的な電力の測定値を表さない。支持点と角度を変える時は取っ手・器・火・光源を一緒に移す。
- 05 の線は文字量と紙の向きを確認する配置記号。原文の再現や可読なテキストを目的としない。
