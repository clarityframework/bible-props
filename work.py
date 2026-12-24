"""work.py: the joiner's and the mason's hands for the bench (base.py). A form says which sticks there are and what they go into; the mortises, the gaps and the shoulders come from here, so they fit at every size.
  W=Work(); W.post('leg a',solid,(0,0,1)); W.rail('front',a,b,'x',at,z,high,thick,('leg a','leg b')); W.rod(..); W.board(..); W.solid(..); return W.done()"""
import sys,math,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import numpy as np, base as B
from build123d import Box,Cylinder,Plane,Pos,Rot,Rectangle,RectangleRounded,Circle,Ellipse,Polygon,Axis,extrude,loft,fillet,chamfer,revolve,sweep,Polyline,Spline,Line,make_face,Sphere,Vector
A=np.array; G=.0003      # the gap of a good joiner
def one(s): q=s.solids() if hasattr(s,'solids') else [s]; return max(q,key=lambda z: z.volume)
def soft(s,r,which=None):
    """rounded edges; where one will not take so much, less"""
    E=[e for e in s.edges() if which is None or which(e)]
    for f in(1,.6,.35,.15):
        try:
            if E: return fillet(E,r*f)
            return s
        except Exception: continue
    return s
def along(ax,k=.9): return lambda e: abs(getattr(e.tangent_at(.5),ax.upper()))>k
def turned(P,at=(0,0,0),smooth=True):
    """P: (r,z) from below, one after the other; a pair of points with the same z is a sharp step. smooth pieces lie between None"""
    runs=[[]]
    for p in P:
        if p is None: runs.append([runs[-1][-1]] if runs[-1] else [])
        elif not runs[-1] or max(abs(runs[-1][-1][0]-p[0]),abs(runs[-1][-1][1]-p[1]))>1e-6: runs[-1].append(p)
    E=[]; f=lambda L: [(a,0,b) for a,b in L]
    for r in runs:
        if len(r)<2: continue
        E.append(Spline(*f(r)) if smooth and len(r)>2 and not any(abs(a[0]-b[0])<1e-7 or abs(a[1]-b[1])<1e-7 for a,b in zip(r,r[1:])) else Polyline(*f(r)))      # a run with a level or an upright piece is cut, not swung
    p0,p1=runs[0][0],runs[-1][-1]; E+=[Line((p1[0],0,p1[1]),(0,0,p1[1])),Line((0,0,p1[1]),(0,0,p0[1])),Line((0,0,p0[1]),(p0[0],0,p0[1]))]; return Pos(*at)*revolve(make_face(E),Axis.Z)
def block(x0,x1,y0,y1,z0,z1): return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)
class Work:
    def __init__(s): s.P={}; s.cuts=[]; s.J=[]
    def solid(s,name,solid,grain=(0,0,1),fine=.018,worn=.5,rub=None,role='body',ang=None): p=B.Part(name,solid,grain,fine,worn,rub); p.role=role; p.ang=ang; s.P[name]=p; return p
    post=solid
    def _fits(s,name,hole,into,deep):
        for m in into: s.cuts.append((m,name,hole)); s.J.append((name,m,deep*.6))
    def rail(s,name,a,b,axis,at,z,hh,tt,into,ten=.0085,deep=.022,share=.70,worn=.5,role='body',r=.0024,through=False,rub=None):
        """a board standing on edge between two posts, a tenon at each end"""
        n=b-a; bx=(lambda l,t,h: Box(l,t,h)) if axis=='x' else (lambda l,t,h: Box(t,l,h)); o=Pos((a+b)/2,at,z) if axis=='x' else Pos(at,(a+b)/2,z); body=soft(bx(n-2*G,tt,hh),r,along(axis)); s.solid(name,o*(body+bx(n+2*deep,ten,hh*share)),(1,0,0) if axis=='x' else (0,1,0),.022,worn,rub,role)
        s._fits(name,o*bx(n+2*deep+2*G,ten+2*G,hh*share+2*G),into,deep)
    def rod(s,name,a,b,axis,at,z,r,into,deep=.016,role='body',belly=1.,rub=None):
        """turned: a round tenon at each end"""
        n=b-a; e=deep; q=.68*r; P=[(q,-n/2-e),(q,-n/2),None,(r*.80,-n/2+.0004),(r*belly,-n*.16),(r*belly,n*.16),(r*.80,n/2-.0004),None,(q,n/2),(q,n/2+e)]; o=Pos((a+b)/2,at,z)*Rot(0,90,0) if axis=='x' else Pos(at,(a+b)/2,z)*Rot(90,0,0)
        s.solid(name,o*turned(P),(1,0,0) if axis=='x' else (0,1,0),.016,.10,rub,role,ang=.14); s._fits(name,o*Cylinder(q+G,n+2*e+2*G),into,deep)
    def tongue(s,name,into,x,y,z0,z1,w,d=None,round_=False):
        """the end of a post that goes on into the board over it"""
        d=d or w; f=(lambda g: Cylinder(w/2+g,z1-z0+2*g)) if round_ else (lambda g: Box(w+2*g,d+2*g,z1-z0+2*g)); o=Pos(x,y,(z0+z1)/2); s.P[name].solid=s.P[name].solid+o*f(0); s._fits(name,o*f(G),(into,),z1-z0)
    def boards(s,name,x0,x1,y0,y1,z0,z1,n,axis='y',gap=.0011,r=.003,rub=None,role='body',worn=.6,edge=None):
        """n boards side by side, the grain along axis"""
        e=np.linspace(x0,x1,n+1) if axis=='y' else np.linspace(y0,y1,n+1); o=[]
        for i in range(n):
            a,b=e[i]+(gap if i else 0),e[i+1]-(gap if i<n-1 else 0); q=block(a,b,y0,y1,z0,z1) if axis=='y' else block(x0,x1,a,b,z0,z1); q=soft(q,r*.6,lambda e_: along(axis)(e_) and e_.center().Z>z1-1e-4); q=soft(q,r,edge or (lambda e_: e_.center().Z>z1-1e-4 and not along(axis)(e_))); k=f'{name} {i+1}'; s.solid(k,q,(0,1,0) if axis=='y' else (1,0,0),.020,worn,rub,role); o.append(k)
        return o
    def peg(s,name,x,y,z1,deep,into,r=.0042,top=True):
        k=Pos(x,y,z1-deep/2)*Cylinder(r,deep-.0012); s.solid(name,soft(k,.0008,lambda e: e.center().Z>z1-.004),(0,0,1),.02,.2)
        for m in into: s.cuts.append((m,name,Pos(x,y,z1-deep/2)*Cylinder(r+G,deep+(.02 if top else 0))))
    def pin(s,name,x,y,z,to,deep,into,r=.0040,proud=.0003):
        """a peg driven in from the side of a post, through its tenon. to: the way it points out ('x+','x-','y+','y-'); x, y: its outer end on the face of the post. it stands out a hair, as they do when the wood has shrunk"""
        g=1 if to[1]=='+' else -1; R_=Rot(0,90,0) if to[0]=='x' else Rot(90,0,0); u=(g,0) if to[0]=='x' else (0,g); C=lambda q,o: Pos(x+u[0]*(o-(deep+o)/2),y+u[1]*(o-(deep+o)/2),z)*R_*Cylinder(q,deep+o); s.solid(name,C(r,proud),(abs(u[0]),abs(u[1]),0),.02,.2)
        for m in into: s.cuts.append((m,name,C(r+G,.02)))
    def less(s,name,solid): s.P[name].solid=one(s.P[name].solid-solid)
    def done(s):
        raw={k:p.solid for k,p in s.P.items()}
        for m,t,h in s.cuts: s.P[m].solid=one(s.P[m].solid-h)
        for m,t,h in s.cuts:      # the shoulder is cut to the face it meets
            bb=lambda q: q.bounding_box(); a,b=bb(s.P[t].solid),bb(s.P[m].solid)
            if min(a.max.X,b.max.X)>max(a.min.X,b.min.X) and min(a.max.Y,b.max.Y)>max(a.min.Y,b.min.Y) and min(a.max.Z,b.max.Z)>max(a.min.Z,b.min.Z): s.P[t].solid=one(s.P[t].solid-s.P[m].solid)
        for p in s.P.values(): p.solid=one(p.solid)
        return list(s.P.values()),s.J
def within(k,limits):
    for q,(a,b) in limits.items():
        if q in k and k[q] is not None and not a<=k[q]<=b: raise B.Misfit(f'{q}={k[q]}: this piece is between {a} and {b} metres there')
def main(kind,form,big=1.):
    import json
    for kn in ([{}] if len(sys.argv)<2 else [json.loads(a) for a in sys.argv[1:]]):
        q=B.make(kind,form,kn,big=big); L,I=B.read(q); print(q.name,len(I['parts']),'parts',I['sides'],'sides',q.stat().st_size//1024,'KB',I['seconds'],flush=True)
