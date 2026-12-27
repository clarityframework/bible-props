from bed import bed,chair,table
from hall import hall
from kitchen import kitchen
from tree import window_tree
from outside import yard
from rooms import *

def write(name):
    save(ROOT/(name+'.glb'))
    parts.clear()

def build():
    start=time.perf_counter()
    rooms()
    shell=dict(parts)
    parts.clear()
    def include(*prefixes):
        for name in list(shell):
            if name.startswith(prefixes):
                parts[name]=shell.pop(name)
    include('Bed','WestWindow','WestPartition')
    bed()
    chair()
    table()
    write('Bedroom')
    include('Hall','EastPartition')
    hall()
    write('Hall')
    include('Kitchen','FrostWindow')
    assert not shell
    kitchen()
    write('Kitchen')
    window_tree()
    yard()
    write('Outside')
    (ROOT/'places.json').write_text(json.dumps(anchors,indent=2)+'\n')
    print('seconds',round(time.perf_counter()-start,2))
if __name__=='__main__':
    build()
