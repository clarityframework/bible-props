# 書く手　写す、読む、伝える

[一覧を開く](preview/sheet.jpg) ／ [12枚と1秒の観察用ページをまとめて開く](preview/layouts-writing-v1.zip) ／ [配置表](layouts.json)

羽根ペンの止まる手、書写の列、旅の手紙、床下の本、焦げた紙、初めての読書、灯に寄せた二冊、父の声、石への刻字、刷り紙、砂地の壺、残る机を扱う。各行に視点の違う5案があり、金色の枠を付けた1案を横1280画素でも収めた。小さな形は位置合わせ用。好みの木や人に交換しても同じ構図を呼び出せる。

## 配置を読む

Python 3.10以降の標準機能だけで動く。展開したフォルダで次を実行する。

```sh
python3 reader.py
python3 reader.py 06d
python3 test_reader.py
```

一つ目は12案と理由、二つ目は開いた本に向かう人の全配置。プログラムでは `reader.load("06d")` を呼ぶ。全案なら `reader.records()`。番号の後の小文字は左から a、b、c、d、e。各選定案に対応する `writing-*.part.json` には読み出し、接地試験用の空き位置、カメラと照明を記録した。

|欄|読み方|
|---|---|
|id / scene / ja / intent|案の番号、分類、日本語名、狙い。chosen が真なら why と revision に選定理由と最後に直した点がある。|
|camera|単位 m。eye から look に向ける。forward と up は正規化済み。高さは height_m。横幅36 mmの撮像面、焦点距離 lens_mm、画面は横16対縦9。focus_m は主題の目印、focus_uv はその画面位置。|
|light|key_to_source は被写体から遠方光源への単位ベクトル。direction は遠方光の方角区分、elevation_deg は仰角。key と fill は主光と補助光の相対強度。色は線形 RGB の係数。locals は全方位の灯の位置、高さ、色、強度。距離 r に対して power / (r² + 0.086) を基準にする。露出は exposure、空気による減衰は extinction。|
|objects|id は案の中で一意。kind で形を引き、word と role で役割を選ぶ。右手系の Z 上、地面0。at_m は底の中心または足元・木の根。既定の正面は −Y。yaw_deg は上から見て反時計回り。size_m は回す前の幅・奥行・高さ。既に倍率を含む。stature_m は試着体の基準身長で、履物や頭布を含む高さは size_m の最後の値。scale は元の形に対する一様倍率。|
|layer / support|front・middle・back は画面上の役割。接点は ground、壁に付く物は wall、台などに乗る物は親の id。datum は地面そのもの。sling は吊り帯で支える組、grasp は掌の下の蓋。04の床には中央に幅1 m、奥行き0.708 m、深さ0.19 mの開口がある。level で床面の高さが取れる。|
|hero / shadow_casters / emitters|主役や主役を作る物、目立つ影を落とす物、炎の根。油灯の芯は灯皿に、細長い窓影は桟に結び付く。全立体が遮光する。|
|title_safe / hold_s / motion|文字用の範囲は左上から x、y、幅、高さを0〜1で指定。面積1/4。カメラ固定の5秒間の動きを文章で示す。見本は静止画。|
|check_stand|配置検査にだけ加える身長1.70 mの人の足元。画面の出演者には含まない。札の size_m は床を含む全体の外接寸法。|

石碑と開封する壺は古代、刷り紙の部屋は活版印刷が普及し始めた中世末期を想定した。衣装や道具は距離の目安。紙の行と石の刻みは大きさの見本で、内容を記した文字は使っていない。

## 絵を作り直す

Linux、Python 3.10以降、NumPy、Pillow、C++17、OpenMP、Embree 4、Noto CJK JP を用意する。ネットワークや鍵は使わない。例は先頭で示したフォルダ内で実行する。モデルを読む処理には同梱の `forms.npz` を使う。描画すると同名の見本が更新される。

```sh
make EMBREE=-lembree4
python3 src/verify.py
python3 src/publish.py
python3 src/paint.py preview 1280 10 01d 02b 03e 04b 05e 06d 07b 08e 09b 10c 11e 12a
python3 src/sheet.py
```

`libembree4.so.4` のみがある環境では `make` でよい。ヘッダの場所は `CPPFLAGS=-I/path/to/include`、並列数は `OMP_NUM_THREADS`、書体の場所は `NOTO` で指定する。紙の書体は NotoSansCJK-Regular.ttc と NotoSerifCJK-Bold.ttc。形を外部で調べる場合は、空のフォルダを用意して `python3 src/model.py 出力先` を実行する。照明を除く全物体と接地確認用の人を一緒にした一時GLBを60個作る。正面と上方向を変換するので GLB の軸は X、Z、−Y の順。

[修正と追加](直し方.md) ／ [絵と部品の出典](資料.md) ／ [検査と残る課題](検査.md) ／ [利用条件](LICENSE)
