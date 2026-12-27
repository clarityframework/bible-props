"""Check decoded metric meshes against the baseline, including both node masks."""
from audit import *
from assembly import hit
from refit import TYPES,KIND,REPLACE,BASIC

def exclusions(k):
    names = "Tree|Leaves|Bark|Bough|Understory|Grasses" if k in OUTDOOR else ""
    names+="|"+{
        "porch":BASIC+"|Tympanum|Church door|Cross|Iron bands|Candle holder|Wax|Flame",
        "cloister":"Cross|Coffin|Lid|Handle|Pall|Pall cross|Floor|Bier",
        "octagon":"High mosaic|High pane|Gold leaf|Cross",
    }.get(k,REPLACE if k in KIND else "")
    return set(names.split("|"))

def summary(items):
    v=np.vstack([p for n,p,f,a,b in items])
    return [len(items),len(v),sum(len(f) for n,p,f,a,b in items),*np.ptp(v,axis=0).round(5)]

def compare(k,rows):
    ref=ROOT/"work"/"reference"
    old=list(blocks(ref/"models"/(k+".glb")))
    new=list(read(k))
    for path,group in [(k,False),("people-"+k,True)]:
        assert all(bool(re.fullmatch(r"P\d{2}",n))==group for n,*_ in blocks(ROOT/"models"/(path+".glb")))
    before=json.loads((ref/"layouts"/(k+".json")).read_text())
    after=load(k)
    for field in ("people","normal","capacity","seats","sequence"):
        assert before[field]==after[field], (k,field)
    a=[r for r in old if r[0] not in exclusions(k)]
    keys={(n,m) for n,_,_,_,m in a}
    assert keys
    b=[r for r in new if (r[0],r[4]) in keys]
    def index(d):
        return sorted(d,key=lambda x:(x[0],x[4]))
    assert len(a)==len(b),(k,len(a),len(b))
    for (n,p,t,h,m),(n1,q,u,g,m1) in zip(index(a),index(b)):
        assert (n,m,h)==(n1,m1,g) and np.array_equal(p,q) and np.array_equal(t,u),(k,n,m)
    rows.append([k,*summary(old),*summary(new),*summary(a),*summary(b),len(after["sequence"]),len(after["people"])])
    return {n:(v,f) for n,v,f,*_ in new}

def shell(k):
    view.active=None
    view.lib.start();view.bank.clear();view.labels.clear();view.load(k);view.lib.commit()
    probes=misses=0
    for x,y,z in [(0.,-4.,1.7),(-2.02,-.721,2.237),(2.25,1.48,1.81)]:
        for a in np.arange(96)*(2*pi/96):
            for slope in [-2,-.8,-.344,-.238,-.079,-.002,0,.046,.214,.412,.62,.89,1.2,1.67,2.3,5,100]:
                n,d=hit([x,y,z],[cos(a),sin(a),slope])
                misses+=n=="sky"
                probes+=1
    assert not misses,(k,misses)
    return probes,misses

def audit_room(k,parts,rows):
    names=set(parts)
    assert not names.intersection("Tree Leaves Bark Bough Understory Grasses".split())
    if k!="cemetery":assert not names.intersection({"Coffin","Pall cross","Lid"})
    if k=="porch":assert {"Tympanum stone","Leaf relief","Oak leaf","Pull ring"}<=names and "Tympanum" not in names
    if k=="cloister":
        assert {"Shroud","Bier planks","Grave bed","Binding"}<=names and "Cross" not in names
        assert parts["Shroud"][0][:,2].min()<=parts["Bier planks"][0][:,2].max()
    if k in OUTDOOR:return
    if KIND.get(k) in ("house","converted") or k in ["niche","linen"]:
        assert {"Lamp foot","Oil bowl","Burner"}<=names and not names.intersection({"Candle holder","Wax"})
    probes,misses=shell(k)
    lit=n=0
    lo=hi=0
    if "Fish lancet" in parts:
        v,f=parts["Fish lancet"];n=len(f)
        sides=np.linalg.norm(v[f]-v[np.roll(f,1,axis=1)],axis=2)
        lo,hi=map(float,[sides.min(),sides.max()])
        assert .03<=lo<=hi<=.15 and n==2304
        for x in np.arange(-5.44,5.44,.094):
            for y in np.arange(-3.54,1.227,.11):
                if hit([x,y,.001],[-.146,1.,.619])[0]=="Fish lancet":lit+=1
        assert lit>100,(k,lit)
    kind=KIND.get(k)
    if kind:
        w,h,count,style=TYPES[kind]
        win="Drum light" if k=="octagon" else "Window reveal"
        windows=(len(parts[win][1])//12 if win in parts else 0)+n//1152
        assert windows==count,(k,windows,count)
        if k=="octagon":
            assert {"Mosaic bed","Cross mount","Cross"}<=names
            assert abs(parts["Dome"][0][:,2].max()-h)<1e-4
            assert abs(parts["Octagonal wall"][0][:,1].max()-.3-w)<1e-4
        else:
            assert abs(parts["Side wall"][0][:,0].max()-.3315-w)<1e-4
            assert abs(parts["Ceiling"][0][:,2].min()+.0045-h)<1e-4
        if k=="pulpit":
            zz=parts["Suspension"][0][:,2]
            assert zz.min()<parts["Sounding board"][0][:,2].max() and zz.max()>h
        fields=[kind,2*w,h,windows,style]
    else:fields=["rock","","","",""]
    rows.append([k,*fields,probes,misses,n,round(lo*1000,2),round(hi*1000,2),lit])

if __name__=="__main__":
    delta=[];rooms=[]
    for k in CATALOG:
        print(k,flush=True)
        audit_room(k,compare(k,delta),rooms)
    for i in range(2,6):
        assert len({r[i] for r in rooms if r[1] not in ("rock","family")})==6
    labels=" ".join(p+"_"+a for p in ["before","after","fixed_before","fixed_after"] for a in "primitives vertices faces width_m depth_m height_m".split())
    write("changes","site "+labels+" steps people",delta)
    write("rooms","site room design_width_m design_height_m windows support rays escapes panes min_mm max_mm lit_samples",rooms)
    print("PASS",len(delta),len(rooms))
