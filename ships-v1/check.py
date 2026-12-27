"""Check exported geometry, buoyancy, per-vertex animation and framing."""
from pathlib import Path
import sys,csv,math
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
from view import reader,load,camera,bank,lib,unit
from vessels import Craft,FLEET,CUBIT,ROOT,V,lin,xyz
from motion import sea,flow,CLIPS,Rotation
import numpy as np


def require(ok,*detail):
    if not ok:raise ValueError(detail)


def framing(key,mode):
    lib.start();bank.clear()
    load(key,0 if key=='lake' else 42,mode)
    v=np.vstack([a[:,:3] for a in bank if a.ndim==2 and a.shape[-1]==15])
    margins=[]
    for front in [False,True]:
        eye,at,fov=camera(key,front)
        d=unit(V(at)-eye);right=unit(np.cross(d,[0.,0.,1.]));up=np.cross(right,d)
        z=(v-eye)@d
        xy=(v-eye)@V([right,up]).T/z[:,None]/np.tan(np.deg2rad(fov/2))
        xy[:,1]*=16/9
        margin=float((1-abs(xy[v[:,2]>-.05]).max())/2)
        require(margin>.026,key,'cropped',front,mode,margin)
        margins.append(margin)
    return min(margins)


def lengths(v):
    return np.sqrt(np.einsum('...k,...k->...',v,v))


def movement(d,read,mode,fit,key):
    clip=d['animations'][mode]
    require(clip['name']==CLIPS[mode],key,'wrong light')
    def stream(i):
        sm=clip['samplers'][i]
        require(sm['interpolation']=='LINEAR' and np.allclose(read(sm['input']).ravel(),np.arange(97)/24),key,'time')
        return read(sm['output']).reshape(97,-1)
    trans,q=stream(0),stream(1)
    require(np.allclose(trans[:,1],fit[:,1]),key,'waterline mismatch')
    require(abs(lengths(q)-1).max()<1.e-5 and np.min((q[1:]*q[:-1]).sum(1))>0,key,'rotation')
    R=Rotation.from_quat(q)
    require(np.allclose(R.as_rotvec()[:,[0,2,1]]*[1,-1,1],np.c_[fit[:,2:4],np.zeros(97)],atol=.00001),
            key,'tilt mismatch')
    turns=R.as_matrix().transpose(0,2,1).astype('f')
    statics=[]
    morph=[]
    for m in d['meshes']:
        pr=m['primitives'][0]
        bind=read(pr['attributes']['POSITION'])
        if 'targets' in pr:
            weight=stream(2)
            deltas=V([read(t['POSITION']).ravel() for t in pr['targets']])
            new=(weight@deltas).reshape(97,-1,3)+bind[None]
            morph.append(new)
        else:
            statics.append(bind)
    nodes=d['nodes'][:-1]
    require(all(np.allclose(n['translation'],0) and np.allclose(n['rotation'],[0,0,0,1])
                and np.allclose(n['scale'],1) for n in nodes),key,'unexpected local transform')
    rigid=np.vstack(statics)
    soft=np.concatenate(morph,axis=1) if morph else None
    # Test every exported position, including yards, rope strands and net weights.
    last=dv=None;worst_mid=worst_ret=0.;jumps=0
    for i in range(97):
        v=rigid if soft is None else np.vstack((rigid,soft[i]))
        p=v@turns[i]+trans[i]
        require(np.isfinite(p).all(),key,'nonfinite')
        if i:
            inc=p-last
            if i>=2:
                mid=500*lengths(inc-dv).max()
                ret=500*(lengths(inc)+lengths(dv)-lengths(inc+dv)).max()
                worst_mid=max(worst_mid,float(mid))
                worst_ret=max(worst_ret,float(ret))
                jumps+=int(mid>22 or ret>10)
            dv=inc
        last=p
    require(jumps==0,key,mode,'jump count',jumps,worst_mid,worst_ret)
    return worst_mid,worst_ret


def water(key,m,k,rows):
    u=lin(-1,1,56)
    rail=np.vstack([m.point(u,1,j) if key!='box' else xyz(m.L*u*.5,m.B*.5*j,m.h) for j in [-1,1]])
    keel=V([0.,0.,-m.d])
    values=[]
    for i,(t,z,roll,pitch,*target) in enumerate(rows):
        mat=Rotation.from_rotvec([roll,pitch,0]).as_matrix().T
        cap=rail@mat+[0,0,z]
        bottom=keel@mat+[0,0,z]
        free=float(min(cap[:,2]-sea(k,m.L,t,cap[:,:2])))
        draft=float(sea(k,m.L,t,bottom[:2])-bottom[2])
        require(free>0 and .4*m.d<draft<1.6*m.d,key,k,'clearance',i,free,draft)
        values.append((draft,free))
    depth,clearance=V(values).T
    return depth.min(),depth.max(),clearance.min()


def record(folder,name,rows):
    with (folder/name).open('w',encoding='utf-8',newline='') as f:
        wr=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        wr.writeheader()
        wr.writerows([{k:round(float(q),6) if isinstance(q,(float,np.floating)) else q
                       for k,q in r.items()} for r in rows])


def main(folder):
    marks=json.loads((ROOT/'stations.json').read_text())
    summary=[];logs=[]
    for key in [*FLEET,'quay']:
        path=ROOT/'models'/(key+'.glb')
        size=path.stat().st_size
        require(size<=25000000,key,size)
        d,read,_=reader(key)
        require(set(row['action'] for row in marks[key])=={'sit','stand'},key,'stations')
        all_v=[]
        for mesh in d['meshes']:
            prim=mesh['primitives'][0]
            pos=read(prim['attributes']['POSITION'])
            require(np.isfinite(pos).all() and read(prim['indices']).max()<len(pos),key,'indices')
            all_v.append(pos)
        names=[m['name'] for m in d['meshes']]
        dimensions=np.ptp(np.vstack(all_v),axis=0)[[0,2,1]]
        if key=='lake':require(abs(dimensions[0]-8.3)<.20 and 'tenon' in names,key,dimensions)
        if key=='grain':
            require(len(set(n for n in names if n.startswith('stock-anchor')))==4
                    and 'coaming' in names and 'steering-sweep' in names,key,'equipment')
        if key=='box':
            require(np.allclose(dimensions,V([300,50,30])*CUBIT,atol=.0001),key,dimensions)
            require({'level-1','level-2','level-3','ramps'}.issubset(names),key,'decks')
        if key=='quay':
            require({'mooring-stones','amphorae','cases','round-turn'}.issubset(names),key,'mooring')
            print(key,size,flush=True)
            continue
        m=Craft(key)
        for k,kind in enumerate(CLIPS):
            fit=flow(m.L,m.B,k)
            clearance=water(key,m,k,fit)
            jump,back=movement(d,read,k,fit,key)
            margin=framing(key,k)
            for i,(t,z,r,p,h,a,b) in enumerate(fit):
                logs.append(dict(name=key,water=kind,frame=i,sec=t,heave_m=z,
                     roll_rad=r,pitch_rad=p,target_heave_m=h,target_roll_rad=a,target_pitch_rad=b))
            summary.append(dict(name=key,water=kind,bytes=size,draft_min_m=clearance[0],
                   draft_max_m=clearance[1],rail_clearance_m=clearance[2],max_midpoint_mm=jump,
                   max_return_mm=back,jump_frames=0,min_image_margin=margin,roll_deg=np.rad2deg(abs(fit[:,2]).max())))
            print(key,kind,round(jump,2),round(back,2),flush=True)
    record(folder,'inspection.csv',summary)
    record(folder,'response.csv',logs)

if __name__=='__main__':
    import json
    main(ROOT)
