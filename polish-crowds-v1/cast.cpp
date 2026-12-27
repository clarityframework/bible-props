// Receive the listening-crowd profiles and pose keys at their original scale.
#include "actor.hpp"
#include <cstring>
extern "C" int build(float* look,float* pose,float* table,int mode,int detail,float* out,int* f,int* counts,float* joints){
    Mesh m;
    Look a; Pose p;
    std::memcpy(&a,look,sizeof a);std::memcpy(&p,pose,sizeof p);
    Actor actor(a,p,table,mode,detail,m);
    V j[55]{};actor.make(j);
    j[18]=actor.neck;
    std::memcpy(joints,j,sizeof j);
    if(m.v.size()>24000||m.f.size()>48000)return 1;
    counts[0]=int(m.v.size());counts[1]=int(m.f.size());
    for(auto &q:m.v){
        for(float v:{q.p.x,q.p.y,q.p.z,q.n.x,q.n.y,q.n.z,q.c.x,q.c.y,q.c.z,q.u,q.v,float(q.part)})*out++=v;
    }
    for(auto &t:m.f){
        *f++=t.a;*f++=t.b;*f++=t.c;*f++=t.mat;
    }
    return 0;
}
