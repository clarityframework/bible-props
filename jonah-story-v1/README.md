# 岸、船倉、海と城壁

[見本のZIP](preview/views.zip)　[名前を伏せた10枚](preview/blind.jpg)　[人を置いた縮尺](preview/scale.jpg)　[発掘記録と石の比較](preview/comparison.jpg)

|図|models の GLB|見どころ|
|---|---|---|
|01a・b|quay|船首越しの港と、荷の脇の乗り板|
|02a・b|hold|船倉と寝ござ。梁の隙間から落ちる光と船板のしみ|
|03a・b|abyss、refuge|山の根と海草の間を沈む水中。ぬれた囲みと光の穴|
|04a・b|gate|アッシリアの門と大路、奥に灰を敷いた庭と空席|
|05a・b|shade、scorched|町の外の小屋。生きたトウゴマと熱風でしおれた姿|

GLB は１単位1 m、上 +Y。生成座標と札は上 +Z。変換は (x, y, z) → (x, z, −y)。材料、凹凸、静止した形と最初のカメラが入る。２台目以降の視点と光は各 `*.part.json` の views。焦点距離は横36 mm換算。札の yaw は真上から反時計回り、+X が0度。stand は x, y, yaw、seat は x, y, 座面高, yaw。船底は別の原点を持つ。海中の２景には歩行面を設けていない。

各ファイルは単独で開ける。差し替えは部品名を使う。波の反射、光の減衰、宙に舞う砂の濃淡と動く海草には付属の描画処理を使う。GLBだけでの表示は照明の設定によって変わる。

```python
from city import gate
from works import aim
from preview import draw
s = aim(gate(), 1)
im, areas = draw(s, 1280, 4, 6)
im.save("court.jpg", quality=95)
```

描画の前にこのフォルダで make を実行する。生成と検査は [直し方](直し方.md) に記載。[寸法と資料の表](SOURCES.md)　[検査・弱点](検査.md)

ZIP は閲覧用。blind.jpg で場所名を伏せて比較し、回答後に key.txt を見る。個別画像は横1920。scale.jpg の人型は比較専用。sign.jpg は壁の２字、wing.jpg は翼の接写。descent.mp4 は横1280、24 fps、５秒、音なし。
