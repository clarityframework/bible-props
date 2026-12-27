import sys
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'src'))
from outer import precinct,garden
from sanctum import courts
from inside import inner
from city import city
from surface import make
for d in ('work','textures','scenes','preview'):(root/d).mkdir(exist_ok=True)
SCENES={'precinct':precinct,'courts':courts,'portico':garden,'ridge':city,'sanctuary':inner}
if not sys.argv[1:]:
    for k,(res,span) in enumerate([(1024,1700),(512,2100),(512,1460),(512,182)]):make(k,res,span)
for name in sys.argv[1:] or SCENES:
    SCENES[name]().save(name)
