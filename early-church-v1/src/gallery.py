from forms import *
def make():
    # The stairs descend towards +Y. A single opening cuts through the hill.
    for s in (-1,1):
        terrain(10.55*s,1,3.42,19.4,36)
        bedrock('Stairwell',s*1.18,-2.89,1.68,.71,5.83,3.46)
        wall('StairParapet',-5.76,-1.47,s*1.06,3.42,4.14,.46,True,.34,True)
        slab('StairParapet',s*1.06,-1.24,3.42,.69,.66,2.31,'Brick')
        slab('StairParapet',s*1.06,-1.24,5.71,.82,.81,.18,'Paving')
        wall('Boundary',-13,14,s*6.13,3.42,4.45,.59,True,.28,True)
        for j in range(6):
            x,y=s*R(2.2,5.6),R(-6.2,6)
            slab('BurialPlot',x,y,3.408,1.12,1.98,.26,'Lime',.84)
            slab('BurialPlot',x,y+.79,3.66,.77,.19,R(.63,1.15),'Lime')
        for j in range(6):
            x,y=s*R(6.6,9),R(-7,11)
            pole('Cypress','Timber',(x,y,3.42),(x,y,5.13),.135,.44)
            h=R(3,6)
            for a in range(6):
                lathe('Cypress','Leaf',(x+R(-.2,.2),y+R(-.2,.2),4.1),[(.05,0),(.39,.35),(.4,h*.52),(.26,h*.81),(.01,h+R(-.5,.31))],(.09,.19,.074),10,rough=.25)
    arch('ParapetArch',0,-1.24,5.81,.726,.5,.31,mat='Brick')
    terrain(0,-11.38,3.42,1.72,11.24)
    terrain(0,8.77,3.42,1.72,20.43)
    for j in range(19):
        slab('Treads',0,-5.61+j*.303,-.19,1.72,.332,3.43-j*.18,'Paving',stone(),b=.012)
    slab('TreadBase',0,-2.92,0,1.68,5.85,.003,'Tuff')
    slab('Floor',0,6.05,-.243,5.2,12.3,.24,'Road',.85)
    bedrock('Crown',0,3.26,2.887,3.8,9.14,.57)
    # A rough, slightly vaulted ceiling; shelves are cavities, not painted marks.
    for s in (-1,1):
        for j in range(4):
            y=.92+1.96*j
            bedrock('Banks',s*1.58,y,1.33,.56,2.14,2.82)
            bedrock('Banks',s*1.048,y+.916,1.31,.76,.172,2.72)
            for i in range(5):
                z=.119+i*.555+R(-.029,.029)
                bedrock('Shelves',s*1.073,y,z,.81,1.98,.178 if i else .26)
                if i<4 and R()<.62:
                    for x,w in pieces(y-.963,y+.869,.84):
                        block('Seals','Lime',(s*R(.738,.802),x,z+.273),(w-.007,.094,.393),stone()*.82,pi/2,.019,.9,1)
                elif i<4:
                    for k in range(3):
                        slab('Shards',s*R(.767,1.1),y+R(-.7,.7),z+.09,R(.08,.31),.14,.043,'Brick',.68,R(-1,1))
        bedrock('Banks',s*.981,3.82,2.52,.69,7.92,.456)
        for j in range(4):
            bedrock('Room',s*1.48,7.23+j*.164,1.35,1.64,.27,2.69)
        bedrock('Room',s*2.32,9.94,1.38,.59,4.48,2.85)
        slab('PaintGround',s*2.027,9.99,.33,.081,3.54,2.13,'Stucco',.85)
        face('Rescue' if s==1 else 'Fishes','ArtSea' if s==1 else 'ArtFish',(s*1.973,10-s*.84,.696),(0,1.68*s,0),(0,0,1.68))
        slab('RoomBench',s*1.76,9.92,0,.48,3.57,.42,'Lime')
        oil('ChamberOil',s*1.571,9.79,.427,-s*pi/2,.736)
    bedrock('Room',0,12.287,1.29,4.52,.61,2.93)
    bedrock('Room',0,10.004,2.93,4.67,4.58,.55)
    slab('PaintGround',0,11.931,.32,3.94,.087,2.226,'Stucco')
    face('Shepherd','ArtPastor',(-.93,11.869,.59),(1.86,0,0),(0,0,1.86))
    face('Anchor','ArtAnchor',(-1.94,11.869,1.15),(.925,0,0),(0,0,.925))
    face('Fish','ArtFish',(1.015,11.869,1.15),(.925,0,0),(0,0,.925))
    slab('Grave',0,11.379,0,2.35,.849,.51,'Lime')
    slab('Grave',0,11.379,.512,2.4,.882,.103,'Paving',.86)
    oil('ChamberOil',-.611,11.055,.619,-1.2,1.39)
    for s,y,z in [(1,-.23,1.25),(-1,2.743,1.278),(1,6.318,1.312)]:
        slab('LampShelf',s*.672,y,z-.076,.471,.363,.08,'Lime')
        oil('GalleryOil',s*.53,y,z+.005,-s*pi/2,1.55)
    for s in (-1,1):
        for _ in range(149):
            y=R(0,7.46)
            a=R(.011,.076)
            slab('Chips',s*R(.419,.688),y,-.014,a*1.52,a,a*.764,'Tuff',R(.65,1),R(-3,3),.019)
        for j in range(4):
            for i in range(3):
                y=.92+1.96*j+R(-.53,.53)
                z=.119+i*.555+R(-.031,.021)
                slab('RoughEdge',s*.692,y,z-.061,R(.28,.89),.15,.132,'Tuff',R(.61,.96),pi/2,.046)
        for j in range(16):
            x,y=s*R(2.01,5.61),R(-8,6)
            for i in range(10):
                h=R(.09,.34)
                pole('Weeds','Reed',(x,y,3.36),(x+R(-.19,.19),y+R(-.16,.16),3.42+h),.009,(.41,.57,.24),4,.001)
    return [[[0,-6.23,3.42]]+[[0,-5.61+.303*j,round(3.24-.18*j,3)] for j in range(19)]+[[0,10.44,0]]]
