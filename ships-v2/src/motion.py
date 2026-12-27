"""Integrate heave, pitch and roll against a least-squares local water plane."""
import ctypes as C
from scipy.spatial.transform import Rotation
from form import *
from functools import lru_cache
lib=C.CDLL(str(ROOT/'work/light.so'))
lib.waterline.argtypes=(C.c_int,C.c_float,C.c_float,C.c_int,C.c_void_p,C.c_void_p)
lib.waterline.restype=None
CLIPS=('morning','day','storm')


def sea(k,L,t,points):
    a=np.ascontiguousarray(points,dtype='f')
    z=np.empty(a.shape[:-1],dtype='f')
    if a.shape[-1]!=2:raise ValueError('expected water plane points')
    lib.waterline(k,L,t,z.size,a.ctypes.data,z.ctypes.data)
    return z


def quaternion(rot):
    # Rotate artist frame (X,Y,Z) to glTF frame (X,Z,-Y).
    return Rotation.from_rotvec(gl(rot)).as_quat()


def matrix(rot):
    return Rotation.from_rotvec(rot).as_matrix().T


@lru_cache(None)
def flow(L,B,mode,x=0.,y=0.,heading=0.,bay=None):
    u,v=np.meshgrid(np.linspace(-.441,.441,13),np.linspace(-.373,.373,7))
    xy=np.stack([u*L,v*B*np.sqrt(1-(2*u)**2)],-1).reshape(-1,2)
    project=np.linalg.pinv(np.c_[np.ones(len(xy)),xy[:,1],-xy[:,0]])
    world=xy@yaw(heading)[:2,:2]+[x,y]
    # Area weights symmetric at rest. Long, beamy hulls respond more slowly.
    hz=V([3.65,3.01,3.52])*(15/L)**.27
    drag=V([.78,.61,.76])
    limit=V([np.inf,.31,.23])
    state=np.zeros(3);velocity=np.zeros(3);frames=[]
    for i in range(-8*96,4*96+1):
        t=i/96
        sample=sea(mode,bay or L,t,world)
        goal=project@sample
        goal[1:]=limit[1:]*np.tanh(goal[1:]/limit[1:])
        acceleration=hz*hz*(goal-state)-2*drag*hz*velocity
        velocity+=acceleration/96
        state+=velocity/96
        if i>=0 and i%4==0:
            frames.append(np.r_[t,state,goal])
    return V(frames)


def clips(L,B):
    result={}
    for k,name in enumerate(CLIPS):
        rows=flow(L,B,k)
        shift=np.zeros((len(rows),3))
        shift[:,2]=rows[:,1]
        result[name]=(shift,quaternion(np.c_[rows[:,2:4],np.zeros(len(rows))]))
    return result
