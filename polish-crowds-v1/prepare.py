"""Rebuild one combined GLB per location from local input directories."""
import argparse,json,time
from pathlib import Path
import numpy as np
from geometry import DATA,export
from parts import unit
from people import dress
from setting import setting

camera={
'hill':([2.55,-17.9,7.63],[0,-1.04,.92],30,[-.832,.506,.392]),
'apart':([-2.375,-11.43,3.21],[.734,1.121,1.416],35,[.65,-.774,.644]),
'lamps':([-4.01,-12.8,3.52],[-.13,-2.77,1.266],38,[.574,.77,.74])
}

def create(root,name,out,revision):
    t=time.perf_counter()
    layers,oil,base=setting(root,name)
    forms,tracks,people,lamps=dress(name,root,oil,revision)
    layers.update(forms)
    out.mkdir(parents=True,exist_ok=True)
    size=export(out/(name+'.glb'),layers,tracks,people)
    print(name,size,len(people),sum(len(f) for v,f in layers.values()),len(lamps),round(time.perf_counter()-t,3),flush=True)
    eye,look,lens,sun=camera[name]
    data=dict(id=name,model=name+'.glb',metres=1,up='Z',revision=revision,parts=[base],camera=dict(eye=eye,look=look,lens=lens),light=dict(key={'hill':[2.721,1.922,1.062],'apart':[3.34,2.538,1.616],'lamps':[.242,.409,.762]}[name],sun=unit(np.array(sun)).tolist(),lamps=lamps),actors=people)
    (out/(name+'.json')).write_text(json.dumps(data,indent=1,allow_nan=False)+'\n')
    assert size<30_000_000

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('names',nargs='*')
    p.add_argument('--out',type=Path,default=DATA)
    p.add_argument('--revision',type=int,default=1)
    a=p.parse_args()
    for k in a.names or camera:create(a.root,k,a.out,a.revision)
