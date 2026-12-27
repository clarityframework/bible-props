"""Assemble and read back an offline proof set. 25 MB = 25,000,000 bytes."""
import io,sys,zipfile
from pathlib import Path
from PIL import Image
from audit import ROOT
out=Path(sys.argv[1])
rooms=['cell','hall']
files=['review.html']
for room in rooms:
    views=sorted((ROOT/room/'views').glob('*.jpg'))
    assert len(views)==(18 if room=='cell' else 10)
    files.extend(str(p.relative_to(ROOT)) for p in views)
    files.extend([room+'/SOURCES.md',room+'/CHECKS.md'])
    if room=='cell':files.append('cell/olive.mp4')
    if room=='hall':files.append('hall/seats.json')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in files:z.write(ROOT/f,arcname=f)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for f in z.namelist():
        data=z.read(f)
        assert data==(ROOT/f).read_bytes()
        if f.endswith('.jpg'):
            image=Image.open(io.BytesIO(data))
            image.load()
            assert image.size==(1920,1080)
        elif f.endswith(('.md','.html')):data.decode('utf8')
print(out.name,len(files),'files',out.stat().st_size,'bytes')
assert out.stat().st_size<=25_000_000
