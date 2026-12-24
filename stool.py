"""stool.py: a square stool on four straight legs, tied by two rings of four rungs, everything mortise and tenon, the edge of the seat stepped back three times: as found charred in Herculaneum (S. T. A. M. Mols, Wooden Furniture in Herculaneum, 1999, through
revistas.um.es/apa 178081, fig. 4; read 24 Dec 2026). The find is given there without its size: h .30 to .46 are ours."""
from work import *
TRY=[dict(w=.55,d=.32),dict(legs='turned',rungs='round'),dict(h=.24,w=.32,d=.32,boards=1)]      # check.py builds these too
WIDEST=dict(w=(.28,.60),d=(.26,.60),h=(.18,.60)); KNOBS=dict(w=.40,d=.40,h=.42,legs='square',rungs='square',boards=2)
def form(**k):
    k={**KNOBS,**k}; within(k,WIDEST); w,d,h=k['w'],k['d'],k['h']; W=Work(); q=.038; x,y=w/2-q/2-.022,d/2-q/2-.022; T=.044; top=h-T; X={'l':-x,'r':x}; Y={'f':y,'b':-y}
    for a in X:
        for b in Y: W.post(f'leg {a}{b}',soft(block(X[a]-q/2,X[a]+q/2,Y[b]-q/2,Y[b]+q/2,0,top-G),.0045,along('z')) if k['legs']=='square' else turned([(.012,0),(.016,.02),(.0125,.05),(.0195,top*.30),None,(.0195,top*.30),(.0195,top*.40),None,(.017,top*.45),(.020,top*.62),None,(.020,top*.62),(.020,top*.74),None,(.0165,top*.78),(.020,top-G)],(X[a],Y[b],0)),(0,0,1),.020,ang=None if k['legs']=='square' else .16)
    f=q/2 if k['legs']=='square' else .0185
    for n,u in(('low',.33),('high',.68)):
        for b in Y: z=top*u+.012; (W.rail(f'{n} {b}',-x+f,x-f,'x',Y[b],z,.028,.018,(f'leg l{b}',f'leg r{b}'),ten=.008,deep=.015,worn=.5) if k['rungs']=='square' else W.rod(f'{n} {b}',-x+f,x-f,'x',Y[b],z,.0125,(f'leg l{b}',f'leg r{b}'),deep=.014))
        for a in X: z=top*u-.012; (W.rail(f'{n} {a}',-y+f,y-f,'y',X[a],z,.028,.018,(f'leg {a}f',f'leg {a}b'),ten=.008,deep=.015,worn=.5) if k['rungs']=='square' else W.rod(f'{n} {a}',-y+f,y-f,'y',X[a],z,.0125,(f'leg {a}f',f'leg {a}b'),deep=.014))
    S=[(0.,.020,h-.020,h),(.009,.0,h-.031,h-.020),(.017,0.,top,h-.031)]      # the edge steps back three times, going down
    rub=lambda V,N: .0030*np.exp(-(V[:,0]/(w*.30))**2-(V[:,1]/(d*.30))**2)*np.clip(N[:,2],0,1)
    n=k['boards']; e=np.linspace(-w/2,w/2,n+1)
    for i in range(n):
        s=None
        for c,_,z0,z1 in S: a=e[i]+(c if i==0 else .0009); b=e[i+1]-(c if i==n-1 else .0009); p=block(a,b,-d/2+c,d/2-c,z0,z1); p=soft(p,.0035 if z1==h else .0018,lambda E_,z1=z1: E_.center().Z>z1-1e-4 or abs(E_.tangent_at(.5).Z)>.9 and z1==h); s=p if s is None else s+p
        W.solid(f'seat {i+1}',one(s),(0,1,0),.020,.6,rub)
    for a in X:
        for b in Y:
            i=min(n-1,int((X[a]+w/2)/w*n)); W.tongue(f'leg {a}{b}',f'seat {i+1}',X[a],Y[b],top-.004,top+.026,.021)
    return W.done()
if __name__=='__main__': main('stool',form)
