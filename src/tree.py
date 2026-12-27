from rooms import *

def window_tree():
    # A forked trunk and arching limbs directly outside the bedroom.
    def branch(a,b,r,k):
        a,b=V(a),V(b)
        name='Canopy' if k<2 else 'Trunk'
        pole(name,'Oak',a,b,r,R(.147,.315),6 if k<2 else 11,r*.56)
        if k:
            angle=R(0,6.28)
            for i in range(3):
                d=angle+i*2.34
                delta=V([.61*cos(d),sin(d),R(-.62,.757)])*R(.15,.31)*1.31**(k-1)
                branch(b,b+(b-a)*.46+delta,r*.619,k-1)
        else:
            for i in range(8):
                u=R(0,6.283)
                base=a+R(.11,1.12)*(b-a)
                delta=unit([R(-.82,.92),cos(u),sin(u)])*R(.106,.206)
                v=unit(np.cross(delta,V([1,.19,.069])))*R(.018,.038)
                p=V([base,base+.43*delta+v,base+.47*delta+[.016,0,0],base+.44*delta-v,base+delta])
                add(name,'Leaf',p,[[0,2,1],[0,3,2],[2,4,1],[2,3,4]],p[:,1:],V([.124,.217,.098])*R(.457,1.47))
    root=V([-6.154,-1.289,.32])
    knee=V([-5.86,-.978,1.259])
    bough=V([-5.94,.221,1.948])
    spur=V([-5.79,.416,1.219])
    for a,b,r in [([-6.21,-1.44,-.194],root,.154),(root,knee,.116),(knee,bough,.088),
                  (knee,spur,.066),(bough,[-6.02,.541,3.27],.061)]:
        pole('Trunk','Oak',a,b,r,.213,12,r*.76)
    for parent,tips in [(root,[[-5.86,-.679,.814],[-5.823,-1.621,1.185]]),
            (knee,[[-5.753,-.516,1.911],[-5.873,-1.277,2.196],[-5.624,-.084,.969]]),
            (spur,[[-5.86,1.383,1.257],[-5.753,.865,.943],[-5.609,.295,1.622]]),
            (bough,[[-5.714,1.432,1.885],[-5.95,1.017,2.383],[-6.029,2.277,2.046]])]:
        for q in tips:
            branch(parent,q,.032,3)
