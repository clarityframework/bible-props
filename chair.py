"""chair.py: a joiner's chair. Two posts from floor to crown, two legs, a frame of four rails with tenons in mortises, turned bars let into round holes, bent slats, a seat of boards hollowed for sitting, pegs.
Every number that two parts share is written once: change width, height, back or legs and the tenon still fits its mortise (base.check proves it)."""
import sys,math,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import base as B
KNOBS=dict(w=.46,d=.43,h=.45,back=.92,legs='taper',slats=3,boards=4,hollow=.010,lean=8.)
TRY=[dict(w=.60,slats=2,boards=5),dict(legs='round',back=1.10),dict(h=.36,w=.38,d=.36,back=.70)]      # check.py builds these too
WIDEST=dict(w=(.36,.75),d=(.34,.6),h=(.28,.6),back=(.6,1.3))
def form(**k):
    from build123d import Box,Cylinder,Plane,Pos,Rot,Rectangle,Polygon,Location,Axis,extrude,loft,fillet,chamfer,revolve,Polyline,Spline,make_face,Line,Vector,Edge,Wire,Face,Solid,Kind,offset,Sphere,scale
    k={**KNOBS,**k}; w,d,h,back,legs=[k[q] for q in('w','d','h','back','legs')]
    for q,(a,b) in WIDEST.items():
        if not a<=k[q]<=b: raise B.Misfit(f'{q}={k[q]}: a chair is between {a} and {b} metres there')
    q=.042; t=.030; rail_h,rail_t=.056,.019; ten_t,ten_in=.0085,.024; top=h-t; x=w/2-q/2-.006; yf=d/2-q/2-.010; yb=-d/2+q/2; P=[]; J=[]; g=.0003      # g: the gap of a good joiner
    R=lambda solid,r,edges=None: _soft(solid,r,edges)
    def leg(sx):
        z=h-rail_h-t-.02; foot=.70 if legs=='taper' else .94
        s=loft([Plane.XY*Pos(sx*x,yf)*Rectangle(q*foot,q*foot),Plane.XY.offset(z)*Pos(sx*x,yf)*Rectangle(q,q)]) if legs!='round' else None
        s=s+Pos(sx*x,yf,(z+top)/2)*Box(q,q,top-z) if s is not None else Pos(sx*x,yf,(z+top)/2)*Box(q,q,top-z)+Pos(sx*x,yf,0)*_turned(z,q)
        return _soft(s.clean(),.0050,lambda e: abs(e.tangent_at(.5).Z)>.9)
    lean=math.tan(math.radians(k['lean'])); kick=.045
    def yc(z): return yb-np.clip(z-h,0,9)*lean-kick*np.clip(1-z/(h*.62),0,1)**1.6      # the middle line of the post, seen from the side
    def post(sx):
        Z=np.r_[np.linspace(0,h*.62,7),h*.70,h*.78,h*.86,h*.94,h,h+.012,h+.03,np.linspace(h+.08,back,5)]; th=np.interp(Z,[0,h*.6,h,back],[.030,q,q,.026]); f=[(yc(z)+a/2,z) for z,a in zip(Z,th)]; b=[(yc(z)-a/2,z) for z,a in zip(Z,th)]
        with_=[Spline(*[(0,)+p for p in f]),Line((0,)+f[-1],(0,)+b[-1]),Spline(*[(0,)+p for p in b[::-1]]),Line((0,)+b[0],(0,)+f[0])]
        s=extrude(make_face(with_),amount=q*.90/2,dir=(1,0,0),both=True); return Pos(sx*x,0,0)*_soft(s,.0055,lambda e: abs(e.tangent_at(.5).X)<.3 or e.center().Z>back-.01)
    L={('l' if s<0 else 'r'):[leg(s),post(s)] for s in(-1,1)}
    zr=top-rail_h/2; S={}      # rails: a board with a tenon at each end
    def rail(name,a,b,axis,at,z,hh,tt,peg=True):
        n=b-a; ten=ten_t; bx=(lambda l,t_,h_: Box(l,t_,h_)) if axis=='x' else (lambda l,t_,h_: Box(t_,l,h_)); c=(a+b)/2; o=Pos(c,at,z) if axis=='x' else Pos(at,c,z)
        body=_soft(bx(n-2*g,tt,hh),.0022,lambda e: abs(getattr(e.tangent_at(.5),axis.upper()))>.9); s=o*(body+bx(n+2*ten_in,ten,hh*.70)); S[name]=(s,(1,0,0) if axis=='x' else (0,1,0)); return o*bx(n+2*ten_in+2*g,ten+2*g,hh*.70+2*g)
    M={}
    M['front']=rail('rail front',-x+q/2,x-q/2,'x',yf+.004,zr,rail_h,rail_t); M['rear']=rail('rail rear',-x+q*.45,x-q*.45,'x',yb-.002,zr,rail_h,rail_t)
    for s,n in((-1,'l'),(1,'r')): M['side '+n]=rail('rail side '+n,yb+q/2,yf-q/2,'y',s*(x+.004),zr-.0002,rail_h,rail_t)
    # tenons that would meet inside one leg are cut to a mitre, as joiners do: here the side ones stop short
    for n,sx in(('l',-1),('r',1)):
        s,ax=S['rail side '+n]; S['rail side '+n]=(s-M['front']-M['rear'],ax)
    Z1,Z2=h*.31,h*.58
    def bar(name,a,b,axis,at,z,r):      # turned: thick in the middle, a round tenon at each end
        n=b-a; e=.017; p=[(0,-n/2-e),(r*.66,-n/2-e),(r*.66,-n/2),(r*.74,-n/2+.0003),(r*1.0,-n*.16),(r*1.0,n*.16),(r*.74,n/2-.0003),(r*.66,n/2),(r*.66,n/2+e),(0,n/2+e)]
        prof=make_face([Polyline(*[(q0,0,q1) for q0,q1 in p[:4]]),Spline(*[(q0,0,q1) for q0,q1 in p[3:7]]),Polyline(*[(q0,0,q1) for q0,q1 in p[6:]]),Line((0,0,p[-1][1]),(0,0,p[0][1]))]); s=revolve(prof,Axis.Z); hole=Cylinder(r*.66+g,n+2*e+2*g); o=(Pos((a+b)/2,at,z)*Rot(0,90,0)) if axis=='x' else (Pos(at,(a+b)/2,z)*Rot(90,0,0)); S[name]=(o*s,(1,0,0) if axis=='x' else (0,1,0)); return o*hole
    f=lambda z: q/2*(np.interp(z,[0,h-rail_h-t-.02],[.70 if legs=='taper' else .94,1.]) if legs!='round' else .62)
    half=lambda z: float(np.interp(z,[0,h*.6,h,back],[.030,q,q,.026]))/2
    M['low l']=bar('low l',float(yc(Z1))+half(Z1)-.0004,yf-f(Z1)-.0004,'y',-x,Z1,.0140); M['low r']=bar('low r',float(yc(Z1))+half(Z1)-.0004,yf-f(Z1)-.0004,'y',x,Z1,.0140)
    M['mid l']=bar('mid l',float(yc(Z2))+half(Z2)-.0002,yf-f(Z2)-.0004,'y',-x,Z2,.0125); M['mid r']=bar('mid r',float(yc(Z2))+half(Z2)-.0002,yf-f(Z2)-.0004,'y',x,Z2,.0125)
    zf=h*.42; M['foot bar']=bar('foot bar',-x+f(zf)+.0004,x-f(zf)-.0004,'x',yf,zf,.0160); M['rear bar']=bar('rear bar',-x+q*.45,x-q*.45,'x',float(yc(zf)),zf,.0135)
    # slats: bent boards let into the posts
    n=k['slats']; U=np.linspace(.30,.885,n) if n>1 else [.8]; slats=[]
    for i,u in enumerate(U):
        z=h+(back-h)*u; hh=(.078 if i==n-1 else .056)*(back-h)/.47; c=.020; W=2*x-q*.90+2*.014; r=(W*W/4+c*c)/(2*c); y0=float(yc(z)); tt=.0125
        ring=Pos(0,y0-c-.001+r,z)*(Cylinder(r+tt/2,hh)-Cylinder(r-tt/2,hh)); s=ring&(Pos(0,y0-c/2,z)*Box(W,.09,hh*1.2)); s=[q0 for q0 in s.solids() if q0.center().Y<y0+.03][0]
        if i==n-1: rr=(W*W/4+.012**2)/(2*.012); s=s&(Pos(0,y0,z+hh/2-rr)*Rot(90,0,0)*Cylinder(rr,.3)); s=s.solids()[0] if hasattr(s,'solids') else s      # the crown rises in the middle
        s=Rot(0,0,0)*s; s=_soft(s,.0030,lambda e: abs(e.tangent_at(.5).X)>.9); slats.append(s); S[f'slat {i+1}']=(s,(1,0,0))
    # the seat: boards on the frame, hollowed, notched round the posts, pegged
    N=k['boards']; y1,y0=d/2+.012,yb-q/2+.004; e=np.linspace(-w/2,w/2,N+1); hol=k['hollow']; R0=((w*.52)**2+hol**2)/(2*max(hol,1e-4)); dish=Pos(0,.055,h+R0-hol)*Sphere(R0) if hol>0 else None; boards=[]
    for i in range(N):
        a,b=e[i]+.0011,e[i+1]-.0011; s=Pos((a+b)/2,(y0+y1)/2,h-t/2)*Box(b-a,y1-y0,t)
        s=_soft(s,.0050,lambda q0: q0.center().Y>y1-.002 and abs(q0.tangent_at(.5).X)>.9); s=_soft(s,.0024,lambda q0: abs(q0.tangent_at(.5).Y)>.9 and q0.center().Z>h-.002)
        if dish is not None: s=s-dish
        for sx in(-1,1): s=s-Pos(sx*x,yb-.0005,h-t/2)*Box(q*.90+.0018,q+.0046,t*3)
        s=max(s.solids(),key=lambda z: z.volume); boards.append(s)
    pegs=[]
    for i in range(N):
        cx=(e[i]+e[i+1])/2; m=max(boards[i].faces().filter_by(lambda f0: f0.normal_at(f0.center()).Z>.7),key=lambda f0: f0.area); 
        for o in(-.24,.24):
            px=cx+o*(e[1]-e[0]); py=yf+.004; hole=Pos(px,py,h-t/2)*Cylinder(.0042+g,t*2); pin=Pos(px,py,h-t/2-.0002+.0002)*Cylinder(.0042,t-.0012); boards[i]=boards[i]-hole; pin=pin-dish if dish is not None else pin; pegs.append(_soft(pin,.0008,lambda q0: q0.center().Z>h-.004)); S.setdefault('_p',[]); 
        S[f'board {i+1}']=(boards[i],(0,1,0))
    S.pop('_p',None)
    cutL={n:[M[q0] for q0 in('front','side '+n,'low '+n,'mid '+n,'foot bar')] for n in 'lr'}; cutP={n:[M[q0] for q0 in('rear','side '+n,'low '+n,'mid '+n,'rear bar')] for n in 'lr'}
    def less(s,C):
        for c in C: s=_one(s-c)
        return s
    foot=lambda V,N: .0022*np.exp(-((V[:,0])/(w*.26))**2)*np.clip(N[:,2],0,1)      # where feet have rested
    front=lambda V,N: .0016*np.exp(-((V[:,1]-y1)/.03)**2)*np.exp(-(V[:,0]/(w*.33))**2)
    for n,sx in(('l',-1),('r',1)):
        l_=less(L[n][0],cutL[n]); P.append(B.Part('leg '+n,l_,(0,0,1),.016)); p=less(L[n][1],cutP[n])
        for s in slats: p=p-s
        p=_one(p); P.append(B.Part('post '+n,p,(0,0,1),.016))
        for m,Q in(('low '+n,(p,l_)),('mid '+n,(p,l_)),('foot bar',(l_,)),('rear bar',(p,))):      # the shoulder is cut to the face it meets
            for c in Q:
                for go in((0,0,0),(0,.0002 if c is p else -.0002,0)) if m!='foot bar' and m!='rear bar' else ((0,0,0),): S[m]=(_one(S[m][0]-Pos(*go)*c),S[m][1])
    for n,(s,ax) in S.items(): P.append(B.Part(n,_one(s),ax,.022 if 'rail' in n else .014,.10 if 'bar' in n or n[:3] in('low','mid') else .5 if 'board' not in n else .6,foot if n=='foot bar' else front if 'board' in n else None))
    for i,s in enumerate(pegs): P.append(B.Part(f'peg {i+1}',_one(s),(0,0,1),.02,.2))
    for n in 'lr': J+=[('rail front','leg '+n,.015),('rail rear','post '+n,.015),('rail side '+n,'leg '+n,.005),('rail side '+n,'post '+n,.005),('low '+n,'leg '+n,.008),('low '+n,'post '+n,.008),('mid '+n,'leg '+n,.008),('mid '+n,'post '+n,.008),('foot bar','leg '+n,.008),('rear bar','post '+n,.008)]+[(f'slat {i+1}','post '+n,.008) for i in range(len(slats))]
    return P,J
def _one(s):
    q=s.solids() if hasattr(s,'solids') else [s]; return max(q,key=lambda z: z.volume)
def _turned(z,q):
    from build123d import Spline,Polyline,Line,make_face,revolve,Axis
    r=q/2; p=[(r*.62,0),(r*.74,z*.05),(r*.52,z*.16),(r*.60,z*.30),(r*.86,z*.62),(r*.70,z*.84),(r*.62,z*.90)]; ring=[(r*.62,z*.90),(r*.98,z*.915),(r*.98,z*.945),(r*.66,z*.96),(r*.90,z*.975),(r*.96,z)]; f=lambda L: [(a,0,b) for a,b in L]
    return revolve(make_face([Spline(*f(p)),Polyline(*f(ring)),Line((r*.96,0,z),(0,0,z)),Line((0,0,z),(0,0,0)),Line((0,0,0),(r*.62,0,0))]),Axis.Z)
def _soft(s,r,which=None):
    """rounded edges; where one will not take so much, less"""
    from build123d import fillet
    E=[e for e in s.edges() if which is None or which(e)]
    for f in(1,.6,.35):
        try:
            if E: return fillet(E,r*f)
            return s
        except Exception: continue
    return s
if __name__=='__main__':
    import json
    for kn in ([{}] if len(sys.argv)<2 else [json.loads(a) for a in sys.argv[1:]]):
        q=B.make('chair',form,kn); L,I=B.read(q); print(q.name,I['parts'].__len__(),'parts',I['sides'],'sides',q.stat().st_size//1024,'KB',I['seconds'])
