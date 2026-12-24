"""base.py: the bench for things made the way a maker makes them.
A form is a list of Part: a build123d solid, the direction its grain runs, and how it is worn by use.
  form(**knobs) -> (parts, joints)
  check()  every tenon reaches its mortise, no two parts pass through each other (it stops, it never warns)
  net()    triangles, sliced across the grain so that a stick can bend; three densities ('' near, .m middle, .s far)
  age()    warp, plane marks, worn corners, knocks. Never modelled in the form itself
  make()   keeps the result as nets/NAME_HASH.npz. Same knobs + same code = same file, nothing is made twice
Only make() needs build123d. read() asks for numpy alone, so a drawing machine does not need CAD.
All lengths are metres. big=1 suits a hand-held thing or furniture; give big=8 or more for masonry (tolerances, wear and sampling grow with it)."""
import math,hashlib,json,os,sys,time,pathlib
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent; NETS=pathlib.Path(os.environ.get('CADNETS',HERE/'nets')); A=np.array
class Misfit(ValueError): pass
class Part:
    def __init__(s,name,solid,grain=(0,0,1),fine=.016,worn=.5,rub=None): s.name,s.solid,s.grain,s.fine,s.worn,s.rub=name,solid,A(grain,float),fine,worn,rub      # rub(V,N) -> metres taken off by use at every point
# ---------------------------------------------------------------- does it fit
def volume(a,b):
    q=a.intersect(b)
    if q is None: return 0.
    try: return float(q.volume)
    except AttributeError: return float(sum(getattr(x,'volume',0.) for x in q))
def check(P,joints,slack=2e-10,big=1.):
    """joints: (tenon part, mortise part, metres it goes in). No two parts share more than a grain of sand; every tenon reaches its depth"""
    B=[p.solid.bounding_box() for p in P]; bad=[]
    for i in range(len(P)):
        for j in range(i):
            a,b=B[i],B[j]
            if min(a.max.X,b.max.X)-max(a.min.X,b.min.X)<=1e-6 or min(a.max.Y,b.max.Y)-max(a.min.Y,b.min.Y)<=1e-6 or min(a.max.Z,b.max.Z)-max(a.min.Z,b.min.Z)<=1e-6: continue
            v=volume(P[i].solid,P[j].solid)
            if v>slack*big**3: bad.append(f'{P[i].name} goes {v*1e9:.1f} mm3 into {P[j].name}')
    n={p.name:p for p in P}
    for t,m,deep in joints:
        a,b=n[t].solid.bounding_box(),n[m].solid.bounding_box(); o=min(min(getattr(a.max,q),getattr(b.max,q))-max(getattr(a.min,q),getattr(b.min,q)) for q in 'XYZ')
        if o<deep: bad.append(f'{t} reaches only {o*1000:.1f} mm into {m}, wanted {deep*1000:.0f}')
    if bad: raise Misfit('; '.join(bad))
# ---------------------------------------------------------------- the net
def _halves(L):
    """the middle first, then the middles of the halves: else every slice leaves its long rest to all the later ones"""
    if len(L)<2: return list(L)
    m=len(L)//2; return [L[m]]+_halves(L[:m])+_halves(L[m+1:])
def net(solid,fine,grain=(0,0,1),tol=.0003,ang=.45):
    from nanocct.BRepTools import BRepTools; BRepTools.Clean_s(solid.wrapped)      # an older net from the making would stay else. and the size of the fault in metres, not relative: a rounding of 2 mm needs three steps, not twenty
    from nanocct.BRepMesh import BRepMesh_IncrementalMesh; BRepMesh_IncrementalMesh(solid.wrapped,tol,False,ang,True); v,f=solid.tessellate(9.,ang); V=A([(p.X,p.Y,p.Z) for p in v]); F=A(f); K=np.round(V*2e5).astype(np.int64); _,i,b=np.unique(K,axis=0,return_index=True,return_inverse=True); V=V[i]; F=b.ravel()[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
    lo,hi=V.min(0),V.max(0); g=np.abs(grain)/np.linalg.norm(grain)
    for ax in range(3):      # sliced across, closest along the grain: where a stick can bend, and no more triangles than that needs
        step=fine if g[ax]>.7 else fine*2.2; n_=int((hi[ax]-lo[ax])/step)
        for c in _halves(np.linspace(lo[ax],hi[ax],n_+2)[1:-1]) if n_ else []:
            d=V[:,ax]-c; d[np.abs(d)<fine*.02]=0; F1=np.roll(F,-1,1); cut=d[F]*d[F1]<0
            if not cut.any(): continue
            E=np.sort(np.stack([F,F1],-1),-1); k=E[...,0]*len(V)+E[...,1]; u,inv=np.unique(k[cut],return_inverse=True); M=np.full(F.shape,-1); M[cut]=len(V)+inv.ravel(); p,q=u//len(V),u%len(V); w=(d[p]/(d[p]-d[q]))[:,None]; V=np.vstack([V,V[p]*(1-w)+V[q]*w]); o=[]
            n=(M>=0).sum(1); o.append(F[n==0]); a,m=F[n==3],M[n==3]; o+=[np.c_[a[:,0],m[:,0],m[:,2]],np.c_[a[:,1],m[:,1],m[:,0]],np.c_[a[:,2],m[:,2],m[:,1]],m]
            a,m=F[n==1],M[n==1]; r=np.argmax(m>=0,1); q=lambda X,d: X[np.arange(len(X)),(r+d)%3]
            if len(a): o+=[np.c_[q(a,0),q(m,0),q(a,2)],np.c_[q(m,0),q(a,1),q(a,2)]]
            a,m=F[n==2],M[n==2]; r=np.argmax(m<0,1)
            if len(a): o+=[np.c_[q(a,2),q(m,2),q(m,1)],np.c_[q(a,0),q(a,1),q(m,1)],np.c_[q(a,0),q(m,1),q(m,2)]]
            F=np.vstack(o)
    return V,F

def normals(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,k],n) for k in range(3)]; return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-15)
def noise(P,f,seed):
    """smooth numbers -1..1 in space, f waves a metre"""
    r=np.random.default_rng(seed); o=0.
    for a in(1.,.5,.25): d=r.normal(size=(5,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); o=o+a*np.sin(P@d.T*2*math.pi*f/a+r.uniform(0,6.28,5)).mean(1)
    return o*1.6
def age(V,F,p,seed,wear,big=1.):
    """nothing here comes from the CAD: hands, years and the wood itself"""
    V=V/big; r=np.random.default_rng(seed); g=p.grain/np.linalg.norm(p.grain); N=normals(V,F); c=V.mean(0); t=(V-c)@g; L=max(np.ptp(t),1e-3); u=t/L*2; side=np.linalg.svd(g[None])[2][1:]; k=wear*p.worn*2
    flat=np.max(np.abs(np.c_[N@g,N@side[0],N@side[1]]),1); D=np.zeros(len(V))
    D-=.00025*k*(.5+.5*noise(V,16,seed+1))+.00025*k*(np.abs(np.sin(t*math.pi/.055+3*noise(V,5,seed+2))))      # plane marks, never two strokes alike
    corner=np.clip((.985-flat)/.12,0,1); D-=corner*k*(.0008+.0026*np.clip(noise(V,7,seed+3)-.15,0,1)**1.3)+(.0004*k*noise(V,3,seed+9))      # corners go first, not evenly
    for q in V[r.choice(np.flatnonzero(corner>.3) if (corner>.3).sum()>20 else len(V),int(3+9*k))]: i=np.linalg.norm(V-q,axis=1); D-=k*r.uniform(.0010,.0030)*np.exp(-(i/r.uniform(.004,.012))**2)*(corner>.1)      # knocks
    if p.rub is not None: D-=p.rub(V*big,N)*wear*2/big
    W=V+N*D[:,None]; bend=(.0009*L/.4)*k*r.normal(size=2); W+=((1-u*u)[:,None])*(bend[0]*side[0]+bend[1]*side[1]); w=math.radians(.35)*k*r.normal()*u; x,y=(W-c)@side[0],(W-c)@side[1]; W+=((np.cos(w)-1)*x-np.sin(w)*y)[:,None]*side[0]+(np.sin(w)*x+(np.cos(w)-1)*y)[:,None]*side[1]; return W*big
def apart(T,step=.0016,far=.05):
    """how far every point is from the nearest other part (to 5 cm): there the joint is drawn"""
    from scipy.spatial import cKDTree
    r=np.random.default_rng(7); S=[]
    for V,F in T: a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; n=np.maximum(1,(np.linalg.norm(np.cross(b-a,c-a),axis=1)/2/step**2).astype(int)); k=np.repeat(np.arange(len(F)),n); u=np.sqrt(r.random(len(k)))[:,None]; v=r.random(len(k))[:,None]; S.append(np.vstack([V,a[k]*(1-u)+b[k]*u*(1-v)+c[k]*u*v]))
    o=[]
    for i,(V,F) in enumerate(T): rest=[q for j,q in enumerate(S) if j!=i] or [V+1e3]; d=cKDTree(np.vstack(rest)).query(V,distance_upper_bound=far)[0]; o.append(np.minimum(d,far))
    return o
def grain(V,p,i):
    g=p.grain/np.linalg.norm(p.grain); a=V@g; S=np.linalg.svd(g[None])[2][1:]; b=V@S[0]; c=V@S[1]; e=np.linspace(a.min(),a.max()+1e-6,13); k=np.clip(np.digitize(a,e)-1,0,11); m=.5*(e[1:]+e[:-1])
    for q in(b,c):      # the grain runs with the stick, also where the stick bends: its middle line is taken away
        w=[.5*(q[k==j].min()+q[k==j].max()) if (k==j).any() else np.nan for j in range(12)]; w=np.array(w); o=~np.isnan(w); q-=np.interp(a,m[o],w[o])
    if np.ptp(b)<np.ptp(c): b,c=c,b
    return np.c_[a-a.min()+4.+4.*(i%9),b+.35*c,np.full(len(V),.05)]
# ---------------------------------------------------------------- keep and read
def key(kind,knobs):
    code=b''.join((HERE/f).read_bytes() for f in('base.py',*(('work.py',) if 'from work import' in (HERE/(kind+'.py')).read_text() else ()),kind+'.py')); return hashlib.sha256(code+json.dumps(knobs,sort_keys=True).encode()).hexdigest()[:10]
def make(kind,form,knobs,wear=.5,seed=1,big=1.):
    """form(**knobs) -> (parts, joints). returns the path of the net"""
    K=dict(knobs); q=NETS/f"{kind}_{key(kind,dict(K,wear=wear,seed=seed,**({} if big==1 else dict(big=big))))}.npz"
    if all(q.with_name(q.stem+x+'.npz').exists() for x in ROUGH): return q
    t0=time.time(); P,J=form(**K); t1=time.time(); check(P,J,big=big); t2=time.time(); NETS.mkdir(parents=True,exist_ok=True)
    for x,(step,fault,wide) in ROUGH.items():
        D={}; T=[]
        for p in P: a=getattr(p,'ang',None) or (.14 if p.worn<=.1 else .45); e=.00008 if p.worn<=.1 or getattr(p,'ang',None) else .0003; T.append(net(p.solid,p.fine*step,p.grain,ang=a if x=='' else max(a*(1+wide),wide*.45),tol=e*fault*big))
        near=apart(T,.0016*min(step,4.)*big,.05*big)
        for i,p in enumerate(P): V,F=T[i]; G=grain(V,p,i); G[:,2]=near[i]; W=age(V,F,p,seed*101+i,wear,big); D[f'V{i}'],D[f'F{i}'],D[f'Q{i}']=W.astype(np.float32),F.astype(np.int32),G.astype(np.float32)
        D['about']=json.dumps(dict(kind=kind,knobs=K,wear=wear,seed=seed,big=big,parts=[p.name for p in P],roles=[getattr(p,'role','body') for p in P],grain=[[float(v) for v in p.grain/np.linalg.norm(p.grain)] for p in P],joints=len(J),sides=int(sum(len(D[f'F{i}']) for i in range(len(P)))),seconds=dict(form=round(t1-t0,2),fit=round(t2-t1,2),net=round(time.time()-t2,2)))); o=q.with_name(q.stem+x+'.npz'); tmp=o.with_name(o.name+f'.{os.getpid()}.npz'); np.savez_compressed(tmp,**D); os.replace(tmp,o)
    return q
LEVELS={'':0.,'.m':.0024,'.s':.0075}      # which net for how small a picture: from so many metres a picture point on
ROUGH={'':(1.,1.,1.),'.m':(4.5,4.,.8),'.s':(14.,14.,1.6)}      # the net made again from the solid itself with a larger step, a larger fault and a wider angle: a round thing stays round, nothing is nibbled away
def level(q,metres):
    """the net for a picture point of so many metres"""
    x=[k for k,v in LEVELS.items() if metres>=v][-1]; o=q.with_name(q.stem+x+'.npz'); return o if o.exists() else q
def read(q):
    """the net as a list of (points, triangles, dict(q=grain and joint numbers)), and the dict about. numpy only"""
    D=np.load(q); I=json.loads(str(D['about'])); return [(D[f'V{i}'].astype(float),D[f'F{i}'],dict(q=D[f'Q{i}'])) for i in range(len(I['parts']))],I
