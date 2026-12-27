"""Build independent portable locations. One metre per unit, local Z up."""
import sys,importlib
from forms import *

PLACES=['Gallery','House','Basilica','Domus','Civic','Cell']
def build(loc):
    parts.clear()
    lights.clear()
    rng.bit_generator.state=np.random.default_rng(91584+PLACES.index(loc)).bit_generator.state
    routes=importlib.import_module(loc.lower()).make()
    dest=ROOT/'models'
    dest.mkdir(exist_ok=True)
    save(dest/(loc+'.glb'),lights)
    (dest/(loc+'.json')).write_text(json.dumps(dict(units='m',up='Z',routes=routes,lamps=lights),indent=2)+'\n')

if __name__=='__main__':
    for loc in sys.argv[1:] or PLACES:build(loc)
