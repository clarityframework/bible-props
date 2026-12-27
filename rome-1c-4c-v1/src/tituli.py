"""Independent Roman capitals. Stroke paths are in units of one cap height."""
from atelier import *

BRIDGE='FACIVNDVM · COERAVIT'
APPROVAL='IDEMQVE · PROBAVIT'
BAKER='EST · HOC · MONIMENTVM'
ATTIC='INSIGNIBVS · VIRTVTIBVS · EORVM · DOMI · FORISQVE · S · P · Q · R'

def curve(x,y,rx,ry,a,b,n=13):
    t=lin(a*pi,b*pi,n)
    return list(zip(x+rx*cos(t),y+ry*sin(t)))

def strokes(c):
    bowl=[(0,1),(.32,1)]+curve(.32,.756,.322,.244,.5,-.5)[1:]+[(0,.512)]
    paths={
        'A':[[(0,0),(.394,1),(.789,0)],[(.149,.368),(.632,.368)]],
        'B':[[(0,0),(0,1)],bowl,[(0,.512),(.342,.512)]+curve(.342,.256,.335,.256,.5,-.5)[1:]+[(0,0)]],
        'C':[curve(.416,.5,.416,.5,.229,1.788,21)],
        'D':[[(0,0),(0,1),(.246,1)]+curve(.246,.5,.508,.5,.5,-.5)[1:]+[(0,0)]],
        'E':[[(.589,0),(0,0),(0,1),(.573,1)],[(0,.53),(.454,.53)]],
        'F':[[(0,0),(0,1),(.571,1)],[(0,.524),(.442,.524)]],
        'G':[curve(.426,.5,.426,.5,.215,1.737,20),[(.731,.115),(.731,.426),(.561,.426)]],
        'H':[[(0,0),(0,1)],[(.702,0),(.702,1)],[(0,.5),(.702,.5)]],
        'I':[[(0,0),(0,1)]],
        'M':[[(0,0),(0,1),(.493,.106),(.987,1),(.987,0)]],
        'N':[[(0,0),(0,1),(.709,0),(.709,1)]],
        'O':[curve(.442,.5,.442,.5,0.,2.,24)],
        'P':[[(0,0),(0,1)],bowl],
        'Q':[curve(.442,.5,.442,.5,0.,2.,24),[(.483,.241),(.788,-.073),(.96,-.106)]],
        'R':[[(0,0),(0,1)],bowl,[(.308,.508),(.674,.014),(.764,-.013)]],
        'S':[[(.621,.849),(.511,.961),(.373,1),(.209,.983),(.066,.897),(.018,.772),(.079,.638),(.546,.381),(.62,.279),(.611,.172),(.536,.061),(.39,0),(.198,.012),(.076,.067),(0,.168)]],
        'T':[[(0,1),(.752,1)],[(.376,1),(.376,0)]],
        'V':[[(0,1),(.389,0),(.779,1)]],
        '·':[[(0,.462),(.032,.52)]]
    }
    return paths[c]


def legend(s,p,text,w,cap,plate=True,c=INK):
    x,y,z=p
    if plate:
        s.b('Travertine inscription field',[x,y+.078,z],[w+.48,.157,cap*1.85],WHITE,CALCITE)
        for sign in [-1,1]:
            s.b('Border',[x,y-.014,z+sign*.884*cap],[w+.48,.116,.036],MILK,CALCITE)
    paths=[]
    pen=0.
    for letter in text:
        if letter==' ':pen+=.133;continue
        ch=strokes(letter)
        left=min(a for path in ch for a,b in path)
        right=max(a for path in ch for a,b in path)
        for path in ch:
            for (a,b),(u,v) in zip(path,path[1:]):
                paths.append((pen+a-left,b,pen+u-left,v,.091 if letter!='·' else .139))
            if len(path)<7 and letter!='·':
                for a,b in (path[0],path[-1]):
                    if b in (0,1):
                        paths.append((pen+a-left-.102,b,pen+a-left+.102,b,.042))
        pen+=right-left+.301
    ratio=w/(pen-.301)
    for i,(a,b,u,v,t) in enumerate(paths):
        q=V([x+(a-(pen-.301)*.5)*ratio,y-.003,z+(b-.5)*cap])
        dst=V([(u-a)*ratio,0,(v-b)*cap])
        width=cap*t*(.623+.377*abs(unit(dst)[2]))
        axis=unit(dst)
        s.b('Incised letters',q+dst*.5-Y*(i%4)*.00026,
            [np.linalg.norm(dst)+width*.429,.0095,width],c,DARK,R=V([axis,Y,np.cross(axis,Y)]))
    s.lines.append([text,[x,y,z],w,cap])
