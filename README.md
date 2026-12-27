# 7世紀のコンスタンティノープル

[部屋のモデル・使い方・資料](constantinople/README.md) ・ [修道士の書く部屋](constantinople/cell/Cell.glb) ・ [宮殿の会議広間](constantinople/hall/Hall.glb)

---

# 紀元30年ごろのエルサレム城門
- 単位はm。壁は幅25.32、基本厚4.50、胸壁を含む最高点10.13。門の開口は幅4.20、頂部まで5.66。[資料](https://github.com/clarityframework/bible-props/blob/3e5f7c58a73e2cc7b18207d894e499ba700982c3/orders/02_town_wall_and_gate.md)にない寸法は映像用に設定しました。
- Blenderで「ファイル → インポート → glTF 2.0」から `Jerusalem.glb` を開きます。壁・門枠・左右の扉・奥の建物と階段・地面・石・木と草の8部品です。内蔵の色画像と法線マップは `maps/` にもあります。
- 外から見て左の `Door_L` と右の `Door_R` は蝶番が原点です。Blenderで回転モードをXYZオイラーにして、Zを両方0°にすると閉じ、左+68°、右−56°で元に戻ります。
- 再生成はPython 3.13の仮想環境で `python -m pip install bpy==5.3.1 numpy==2.5.5 scipy==1.18.1 pillow==13.0.0` を実行します。
- `python render.py --output test --views morning --eye -3.45 14.65 1.7 --target -1.055718 0 4.554865 --lens 27 --sun .84 .37 .395 7.25 --open 1` で視点、注視点、焦点距離（mm）、太陽の方向と強さ、開き具合（0で閉）を指定できます。
- `python render.py` は高精細な形から `views/` の5枚を生成します。`python export.py` で軽量版GLBと画像を再生成し、`python render.py --glb Jerusalem.glb --output test` で軽量版を描画できます。
- 1280×880、Cycles、CPU 4スレッド、最大40サンプルでの実測は朝242秒、昼497秒、夕237秒、壁まで3mの近景627秒、閉門364秒です。初回の組み立ては別に30秒。一部は動画と同時に描画しました。
- `approach.mp4` は目の高さ1.7mで門へ1.5m進む4秒間（24fps）。3地点の朝の光を各コマの形に合わせて補間します。生成と全96コマの検査手順は `movie.py` 冒頭にあります。
- 形・色・模様はすべて本作用に生成し、写真や外部素材は使用していません。素材の権利は元リポジトリの方針に従い、第三者への使用許諾はありません。
