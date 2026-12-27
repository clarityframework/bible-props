"""Prepare a reproducible, size-limited set of full-width JPEGs."""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo
from PIL import Image
from views import SHOTS

root=Path(__file__).resolve().parent.parent
preview=root/'preview'
preview.mkdir(exist_ok=True)
guide="""石造住宅と中庭   |   見どころと制約

最初に court_night、次に section_night を開くと、中庭と階上の位置が分かります。
すべて横1920、縦1080の静止画です。光と影は立体の形状から計算しています。

庭と通路
  court_night / court_0800    中庭の全景。左に石の水がめ、右に外階段。
  coalyard_night              炭に近い低い視点。手前に着座の目安を2体。
  passage_night               門の外から低い通路を抜けて庭を見る。
  stairs_night                すり減った踏み面と上階の入り口。
  gate_night / gate_0800      門、壁際の石の腰掛け、外の道。
  scale_0630                  中庭、階段、戸口に高さ1.70mの目安を置いた図。

断面と上階
  section_night / section_0800  屋根と手前の壁、周囲の建物を外した同じ立体。
  seats_night / seats_0800      半円の3列、油灯、石の机。

同一カメラで石の腰掛けを比較
  stone_night     午前2時半。赤い炭と月光。
  stone_grey      夜明け前。灰をかぶった炭。
  stone_0630      太陽高度10度。庭の床は日陰。
  stone_0800      太陽高度28度。炉まで直射が届く。

接写5点
  embers_night    炭の割れ目と灰
  basket_0630     編んだかごとまきの束
  tread_0800      段鼻のくぼみ
  vessel_0800     水面と石のかめ
  lamp_night      油灯と紙の巻き口

弱いところ
  上階の配置、彩色の鮮やかさ、器や机の寸法には推定が含まれます。
  炭が灰に変わる過程は静止画ごとの材質差です。炭の形は崩れません。
  人型は画角と寸法の確認用です。顔や指は作り込んでいません。
  路地は外観用で、隣棟の奥の部屋はありません。暗い影には細かな粒が残ります。
"""
contents={'README.txt':guide.encode('utf8')}
for name in SHOTS:
    data=(root/'out'/(name+'.jpg')).read_bytes()
    with Image.open(BytesIO(data)) as im:
        im.load()
        assert im.size==(1920,1080) and im.mode=='RGB'
    contents[name+'.jpg']=data
assert len(contents)==len(SHOTS)+1
buffer=BytesIO()
with ZipFile(buffer,'w') as z:
    for name,data in contents.items():
        info=ZipInfo(name)
        info.external_attr=0o100644<<16
        z.writestr(info,data)
size=buffer.tell()
assert size<=25_000_000,size
with ZipFile(buffer) as z:
    assert z.testzip() is None and z.namelist()==list(contents)
    for name in contents:
        assert z.read(name)==contents[name]
archive=preview/'jerusalem-house-1c-v1.zip'
archive.write_bytes(buffer.getvalue())
(preview/'court_night.jpg').write_bytes(contents['court_night.jpg'])
print(archive.name,size,'bytes',len(SHOTS),'JPEGs, 1 guide, CRC OK')
