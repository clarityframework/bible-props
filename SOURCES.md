# 出典と条件

| 項目 | 出典・条件 | 用途 |
|---|---|---|
| 車、敷地、建物、小物 | 本実装の座標、断面曲線、回転体、プレートと配置規則 | 寸法と色は作画用に設定した。特定の施設や車種の測量データ、標章、外部のモデルは使用していない |
| 路面、塗装、布地、コンクリート、結露 | `export.py`、`render.py`、`shade.cpp` の周期模様、固定乱数と高さの差分 | 色・法線・曇りを計算している。写真からの切り抜きや投影は行っていない |
| 照明と縮尺の見比べ | [Rooftop Night](https://polyhaven.com/a/rooftop_night) と [Suburban Parking Area](https://polyhaven.com/a/suburban_parking_area)。[配布条件](https://polyhaven.com/license) は [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | 駐車場の点灯部、空、車の大きさと植栽の見え方を目視比較。環境画像を照明、背景、テクスチャには使わず、収録もしていない |
| 交差計算 | [Embree 4](https://github.com/RenderKit/embree)、Apache 2.0 | 外部ライブラリをローカルでリンクする |
| 動画の圧縮 | [FFmpeg](https://ffmpeg.org/legal.html) の libx264 対応版 | 導入済みコマンドをローカルで実行する。配布に実行ファイルを含めていない |
| 互換性確認 | [glTF Validator](https://github.com/KhronosGroup/glTF-Validator)、[Blender](https://www.blender.org/) 4.3.2 | 3ファイルの検証、同時読み込み、支点と寸法の確認。検査用ソフトは同梱していない |

## 表現上の限界

1. 入口の外に置いた車椅子と移動用ベッドは遠景では小さい。建物だけを切り取ると、施設の用途を特定しづらい。初見の第三者による識別試験は未実施。
2. 植え込みと遠い木の葉は面の集まりなので、近くまで寄ると輪郭に角が残る。
3. ガラスの水分は表面上の位置で制御する。個別の水滴が合体して流れ落ちる現象は含まない。タイヤの接地も静止荷重の近似。
