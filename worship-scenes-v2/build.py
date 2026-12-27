import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from arrange import *
from refit import replace
import re,form
from copy import copy


def create(k,ref=False):
    folder=ROOT/'work'/'reference' if ref else ROOT
    form.ROOT=folder
    s=Assembly(k).build()
    rows=[]
    if ref:s.save(k)
    else:
        rows=replace(s)
        actors=copy(s)
        actors.parts={pair:s.parts.pop(pair) for pair in list(s.parts) if re.fullmatch(r'P\d{2}',pair[0])}
        s.save(k)
        actors.save('people-'+k)
    (folder / "lamps" / (k + ".json")).write_text(json.dumps(s.lamps) + "\n")
    layout = dict(
        key=k,
        case=s.meta,
        people=s.actors,
        seats=s.seats,
        lamps=s.lamps,
        mode=s.mode,
        sequence=[dict(step=i + 1, label=e) for i, e in enumerate(s.meta["steps"].split("→"))],
        normal=s.regular,
        capacity=len(s.actors),
    )
    (folder / "layouts" / (k + ".json")).write_text(json.dumps(layout, indent=2, ensure_ascii=False) + "\n")


    return rows

if __name__ == "__main__":
    import shutil
    ref='--baseline' in sys.argv
    folder=ROOT/'work'/'reference' if ref else ROOT
    for sub in ["models","layouts","lamps"]:
        (folder/sub).mkdir(exist_ok=True,parents=True)
    if ref:shutil.copytree(ROOT/'textures',folder/'textures',dirs_exist_ok=True)
    tree_rows=[]
    keys=[k for k in sys.argv[1:] if not k.startswith('--')]
    for k in keys or CATALOG:
        tree_rows.extend(create(k,ref))
    if not keys and not ref:
        with open(ROOT/'planting.csv','w',newline='') as fp:
            w=csv.writer(fp,lineterminator='\n')
            w.writerow('site x_m y_m z_m height_m'.split())
            w.writerows(tree_rows)
