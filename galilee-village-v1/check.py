from build import *
from shoot import *
import csv
import zipfile

def write(name,heads,rows):
    with (ROOT/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(heads.split());w.writerows(rows)
def audit():
    names=['basalt','chalk','farm','fold','quay','hall']
    result=[];paths=[];studies=[]
    for k in names:
        file=ROOT/'models'/(k+'.glb')
        raw=file.read_bytes()
        assert len(raw)<=30000000 and raw[:4]==b'glTF'
        obj=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
        lib.start();bank.clear()
        objects=[m for m in obj['meshes'] if m['name']!='Scale_170']
        load(k,omit=('Scale_170',))
        lib.commit()
        material=defaultdict(list)
        for i,m in enumerate(objects):
            v,f=bank[len(obj.get('images',[]))+2*i:][:2]
            if not np.isfinite(v).all() or f.max()>=len(v):raise ValueError(m['name'])
            material[m['name']].append(v[:,:3])
            if m['name']=='Continuous_land':
                p=np.load(ROOT/'work'/(k+'.npz'))
                P=np.stack([p['x'],p['y'],p['z']],axis=-1)
                ny,nx=P.shape[:2]
                assert np.array_equal(f,faces(ny,nx))
                gap=abs(v[:,:3]-P.reshape(-1,3).astype('f')).max()
                assert gap==0 and (np.diff(P[0,:,0])>0).all() and (np.diff(P[:,0,1])>0).all()
                assert P[...,0].max()>=4000
        m={tag:np.vstack(values) for tag,values in material.items()}
        def path(name,start,end,width=.50):
            # A vertical curtain at 2 cm intervals. Sweep the width horizontally.
            a=V(start);b=V(end);L=np.linalg.norm(a-b)
            u=unit(np.cross(Z,b-a)) if L else X
            t,d=np.meshgrid(lin(0,1,max(1,ceil(L/.02))),lin(-width/2,width/2,ceil(width/.02)))
            p=np.ascontiguousarray((a+t[...,None]*(b-a)+d[...,None]*u).reshape(-1,3),'f')
            misses=lib.clear(len(p),ptr(p),C.c_float(1.70))
            paths.append([k,name,*start,*end,width,1.70,len(p),misses])
            if misses:raise ValueError((k,name,len(p),misses))
        if k in ('basalt','chalk'):
            path('lane',(0,-11,.084),(0,-4.85,.084))
            path('room',(0,-1.03,.081),(0,2.77,.081))
            for j in range(16):
                y=-5.1+.309*j;z=(j+1)*.18+.039
                path('riser_%02d'%j,(-5.014,y+.069,z),(-5.014,y+.241,z))
            assert abs(m['House_Stairs'][:,2].max()-2.88)<.008
            assert abs(np.ptp(m['Draw_170'][:,2])-1.70)<.001
            assert np.allclose(np.ptp(m['Repair_panel'],axis=0)[:2],[2,1.5],atol=.001)
            # Verify both palm centres against the mesh end rings of the hauling rope.
            rope=m['Pull'].reshape(2,-1,3)[:,:-1].mean(1)
            hands=V([1,-3.581,1.103])+V([-.061,.061])[:,None]*unit(V([0,1.052,1.217]))
            v=rope[1]-rope[0]
            q=((hands-rope[0])@v)/np.dot(v,v)
            err=np.linalg.norm(rope[0]+q[:,None]*v-hands,axis=1)
            assert max(err)<.001 and np.all((q>0)&(q<1))
            assert np.all(np.linalg.norm(hands-[1,-4.,1.34],axis=1)<.64)
            clearance=np.linalg.norm(m['Well_coping'][:,:2]-[1,-2.93],axis=1).min()-.17
            assert clearance>.05
            studies.extend([[k,'palm_to_line',max(err)],[k,'bucket_vertex_clearance',clearance],
                            [k,'stairs_top',m['House_Stairs'][:,2].max()]])
        if k=='quay':
            path('pier',(0,1.41,.673),(0,12.51,.673),.61)
            width=np.ptp(m['Quay'][:,0])
            assert abs(width-1.8)<.02
            studies.append([k,'pier_width',width])
            assert abs(np.ptp(m['Pool'][:,2])-.70)<.001
        if k=='hall':
            path('vestibule',(-8.,0,.151),(-3.13,0,.151),.60)
            path('west_aisle',(-3.19,-2.8,.158),(-3.19,2.8,.158),.53)
            elev=m['Seat'][:,2].max()-m['Raised'][:,2].max()
            assert .437<elev<.45
            foot=m['Seated_170'][:,2].min()-m['Raised'][:,2].max()
            assert abs(foot)<.006
            seat=m['Seat'];section=seat[(seat[:,1]>3.58)&(abs(seat[:,0]-1.27)<.64)]
            assert abs(section[:,2].max()-.54)<.005
            studies.extend([[k,'seat_height',elev],[k,'foot_to_floor',foot]])
        if k=='fold':path('gate',(-.325,-5.11,.18),(-.325,-3.19,.18),.73)
        if k=='farm':path('wayside',(-8.52,-6.44,.182),(-8.52,-3.46,.182))
        result.append([k,len(raw),len(obj['nodes']),len(obj['meshes']),nx,ny,float(gap)])
        print(k,result[-1],flush=True)
    write('geometry','model bytes nodes meshes grid_x grid_y transition_gap_m',result)
    write('passage','model path x0 y0 z0 x1 y1 z1 width height samples blocked',paths)
    write('reach','model check distance_m',studies)

def lighting():
    rows=[];folder=ROOT/'work/light'
    folder.mkdir(exist_ok=True)
    for key in ['a1','b1','c1','d1','e1','f2']:
        for mode in range(4):
            a=picture(key,640,2,8,mode=mode)
            Image.fromarray(a).save(folder/(key+'-'+str(mode)+'.jpg'),quality=90)
            y=a@[.2126,.7152,.0722]
            p,q=np.percentile(y,[5,95])
            assert q-p>30 and np.mean(y<4)<.15 and np.mean(y>253)<.15,(key,mode,p,q)
            rows.append([key,mode,round(p,3),round(q,3),round(100*np.mean(y<4),3),round(100*np.mean(y>253),3)])
    write('light','shot mode p05 p95 near_black_pct near_white_pct',rows)
def pack():
    archive=ROOT/'preview/village.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for key in shots:
            f=ROOT/'work/gallery'/(key+'.jpg')
            with Image.open(f) as im:
                if im.size!=(1280,720):raise ValueError(f)
            z.write(f,'views/'+f.name)
        for name in ['README.md','直し方.md','資料.md','blind.html','geometry.csv','passage.csv','reach.csv','light.csv']:
            z.write(ROOT/name,name)
        for k in ['a1','b1','c1','d1','e1','f2']:
            for j in range(4):
                f=ROOT/'work/light'/(k+'-'+str(j)+'.jpg')
                z.write(f,'lights/'+f.name)
    print(archive.stat().st_size,'bytes')
    assert archive.stat().st_size<25000000
if __name__=='__main__':
    audit();lighting();pack()
