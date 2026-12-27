"""Bundle the checked stills and motion study without recompression."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo
from io import BytesIO
from PIL import Image
from views import SHOTS
import subprocess
import json

root=Path(__file__).resolve().parent.parent
preview=root/'preview'
preview.mkdir(exist_ok=True)
readme="""小さな家　夜から朝の光

全景と光
bed_night      消灯後。窓の外から葉の影が差す。
wake_0400      伏せた電話の下から漏れた光。枕と台の間を見る。
sink_0510      日の出前の台所。霜の窓、丸い温度計、日付を省いたカレンダー。
entry_1830     玄関の天井灯。戸を閉めた状態。
door_1830      同じ玄関。戸を86度開いた状態。
yard_0510      郵便受け、アプローチ、木のさく、霜の残る車。

接写
table_0400     眼鏡、コップ、本、伏せた電話
duvet_night    ふとんの裏地と縁
chair_night    椅子と上着、薄いカーテン
nails_1830     くぎ、エプロン、ひもを掛けた箱、かばん
keys_1830      鍵の皿と靴の手入れ用ブラシ
pot_0510       窓の霜、鉢植え、やかん
dishes_0510    流しの皿とコップ
frost_0510     車に残る霜

寸法
bedscale_0510、doorscale_1830、sinkscale_0510 の人型は身長1.70m。
立体本体には含めていない。

動き
leaves.mp4 は4秒の無音ループ。窓の外の枝を動かして、ベッドと床の影を再計算した。

弱いところ　影響の大きい順
1. 車は外観用。車内と車輪の奥の機構は省略し、霜の不透明な面で窓を覆っている。
2. ふとんと上着は姿勢を固定した布。座ったり袖を引いたりしても変形しない。
3. ガラスの屈折や電話の反射光は近似。霜の結晶と枝の一部に反復が見える。
4. 隣家は窓越しの形だけ。カレンダーや写真には読める字や顔を入れていない。
"""
payload={'README.txt':readme.encode('utf8')}
for shot in SHOTS:
    data=(root/'out'/(shot+'.jpg')).read_bytes()
    with Image.open(BytesIO(data)) as im:
        im.load()
        assert im.size==(1920,1080) and im.mode=='RGB'
    payload[shot+'.jpg']=data
movie=root/'out/leaves.mp4'
m=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(movie)]))['streams'][0]
assert m['nb_frames']=='96' and float(m['duration'])==4
payload['leaves.mp4']=movie.read_bytes()
b=BytesIO()
with ZipFile(b,'w') as archive:
    for name,data in payload.items():
        entry=ZipInfo(name)
        entry.external_attr=0o100644<<16
        archive.writestr(entry,data)
size=b.tell()
assert size<=25_000_000,size
with ZipFile(b) as archive:
    assert archive.testzip() is None and archive.namelist()==list(payload)
    assert all(archive.read(name)==data for name,data in payload.items())
(preview/'modern-home-v1.zip').write_bytes(b.getvalue())
(preview/'bed_night.jpg').write_bytes(payload['bed_night.jpg'])
print(len(SHOTS),'images, video and notes,',size,'bytes, CRC and contents OK')
