"""Run on the exported before and after geometry, independently of the stills."""
import csv
import cards
from refit import HOUSES
from measure import *
from vessels import FLEET

ALLOW={
    'grain':'frames grain-sacks grain-sacks-tie grain-sacks-seam',
    'trader':'frames',
    'quay':'''cases bindings sheds roof door window door-grip roof-beam
        patch-0 patch-1 patch-2 patch-3 patch-4 patch-5 door-shade door-braces crosspiece
        sill jamb lintel window-frame parapet roof-room roof-cap slats''',
    'box':'''open-side far-side cover ends bins uprights joists hinge amphorae handles
        feed feed-tie sheaf straw-cord straw-end straw rungs roof-boards eave tie gable
        rake stems end-wales tarred-side fender peg-head wale light-post window-edge
        ridge gate gate-jamb gate-rail gate-brace gate-lintel gangplank stall-post rails ladder'''
}
def compare():
    for key in [*FLEET,'quay']:
        original={(n,k):(p,f) for n,k,p,f in meshdata(key,True)}
        revised={(n,k):(p,f) for n,k,p,f in meshdata(key)}
        if key not in ALLOW:
            path='models/'+key+'.glb'
            assert (ROOT/path).read_bytes()==(ROOT/'work'/'reference'/path).read_bytes()
        for label in sorted(set(original)|set(revised)):
            if label[0] in ALLOW.get(key,'').split():continue
            p,f=original[label];q,h=revised[label]
            assert np.array_equal(p,q) and np.array_equal(f,h),(key,label)
            yield (key,*label,len(p),len(q),len(f),len(h),*np.ptp(p,axis=0).round(6),*np.ptp(q,axis=0).round(6))
def table(path,header,rows):
    with (ROOT/path).open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n');out.writerow(header.split());out.writerows(rows)

def cargo():
    g={n:p for n,k,p,f in meshdata('grain')}
    p=g['grain-sacks'].reshape(-1,14,21,3)
    heights=np.ptp(p[:,:,:,2],axis=(1,2))
    assert len(p)==84 and min(heights)>=.6 and max(heights)<=.9
    assert len(np.unique(heights.round(6)))==len(p)
    assert np.ptp(p[:,8,:,0],axis=1).max()<np.ptp(p[:,3,:,0],axis=1).min()*.35
    assert min(p[:,10,:,2].min(1)-p[:,-1,:,2].max(1))>.04
    assert len(g['grain-sacks-tie'])==84*(32+4+4)*6
    yield 'grain','sack','count',len(p)
    for i,h in enumerate(heights):yield 'grain',i,'height_m',round(h,6)

def harbour():
    g={n:p for n,k,p,f in meshdata('quay')}
    boards=g['cases'].reshape(16,25,24,3)
    bind=g['bindings'].reshape(16,6,24,3)
    height=np.maximum(bind[:,:,:,2].max((1,2)),boards[:,:,:,2].max((1,2)))-1.409
    widths=np.c_[np.ptp(boards[:,:20,:,2],axis=2),np.ptp(boards[:,20:,:,1],axis=2)]
    assert max(height)<=.9 and widths.min()>=.1 and widths.max()<=.2
    yield 'quay','cases','max_height_m',round(max(height),6)
    yield 'quay','boards','min_width_m',round(widths.min(),6)
    yield 'quay','boards','max_width_m',round(widths.max(),6)
    j=g['jamb'].reshape(6,48,3)
    s=g['sill'].reshape(6,24,3)
    h=g['lintel'].reshape(6,24,3)
    clear=h[:,:,2].min(1)-s[:,:,2].max(1)
    bellies=g['sheds'].reshape(6,72,3)
    windows=g['window'].reshape(-1,24,3).mean(1)
    rows=[]
    for i,(x,w,H,dh,n,a) in enumerate(HOUSES):
        assert 1.8<=round(clear[i],6)<=2. and np.isclose(clear[i],dh) and np.isclose(np.ptp(j[i,:,2]),dh)
        ext=np.ptp(bellies[i],axis=0)
        nw=sum(abs(windows[:,0]-x)<w/2)
        assert np.allclose(ext[[0,2]],[w,H]) and nw==n
        rows.append((w,H,n,len(g['patch-'+str(i)])))
        yield 'quay','door-'+str(i+1),'height_m',round(clear[i],5)
    assert all(len(set(column))==6 for column in zip(*rows))

def ark():
    walls='tarred-side fender peg-head wale window-edge light-post gate gate-jamb gate-rail gate-lintel gangplank ends stems end-wales gable eave'.split()
    m={n:p for n,k,p,f in meshdata('box')}
    assert np.allclose(np.ptp(np.vstack(list(m.values())),axis=0),[135,22.5,13.5],atol=1.e-5)
    pairs,minimum=overlap({n:m[n] for n in walls})
    assert not pairs and minimum>=.001,(pairs,minimum)
    yield 'box','wall','overlap',sum(pairs.values())
    yield 'box','wall','min_offset_mm',round(1000*minimum,5)
    yield 'box','peg','count',len(m['peg-head'])//24
    rails=m['window-edge'].reshape(2,2,24,3)
    mount('box')
    for i,s in enumerate((-1,1)):
        lower=max(rails[i,0,:,2]);upper=min(rails[i,1,:,2])
        assert abs(upper-lower-.45)<1.e-5
        posts=m['light-post'].reshape(2,102,24,3)[i].mean(1)
        gaps=(posts[1:,0]+posts[:-1,0])*.5
        probes=[[x,s*11.35,z] for x in gaps for z in [lower+.005,(lower+upper)*.5,upper-.005]]
        distances=ray(probes,[0,-s,0])
        assert min(distances)>.689,(s,min(distances),probes[np.argmin(distances)])
        yield 'box','openings-'+str(i),'count',len(gaps)
        yield 'box','openings-'+str(i),'height_mm',round(1000*(upper-lower),4)
    for label in ['ladder','rungs','bins','feed','amphorae','straw']:
        for i,b in enumerate([-4.87,-.37,4.13]):
            n=sum((m[label][:,2]>=b)&(m[label][:,2]<b+3.9))
            assert n>0,(label,i)
            yield 'box',label+'-'+str(i+1),'vertices',n

def inspect_all():
    for k in ('grain','trader'):
        n,out,gap=shell(k)
        assert out==0 and gap>0
        wale=next(p for name,mat,p,f in meshdata(k) if name=='wale')
        assert len(wale)==2*3*117*10
        yield k,'frame','vertices',n
        yield k,'frame','outside',out
        yield k,'frame','min_clearance_mm',round(gap,4)
        yield k,'frame-v1','outside_or_missed',shell(k,True)[1]
    yield from cargo()
    yield from harbour()
    yield from ark()
    yield from cards.verify()

if __name__=='__main__':
    table('unchanged.csv','key part material vertices_a vertices_b triangles_a triangles_b x_a y_a z_a x_b y_b z_b',list(compare()))
    table('dimensions.csv','key part metric value',list(inspect_all()))
    print('checked')
