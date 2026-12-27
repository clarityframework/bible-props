// Compile against the source headers from table-meal-motion-v1.
#include "projection.hpp"
#include "table.hpp"
#include <cstring>
extern "C" void meshes(int which,Cast *c,V *pose,float *cue,V *where,Thing *objects,int *sizes,float *xyz,int *tris){
    Mesh m;
    Cast d=*c;
    d.mode=2;
    d.count=1;
    d.end[0]=d.end[1]=1.194f;
    if(which==0) actor(m,d,{pose,cue,{where->x,where->y,0},where->z,0},2,0);
    if(which==1||which==2) vessel(m,objects[which-1],2);
    if(which==3) {
        d.count=0;
        stage(m,d,where);
    }
    sizes[0]=int(m.v.size());sizes[1]=int(m.f.size());
    if(!xyz) return;
    for(auto q:m.v){
        for(float v:{q.p.x,q.p.y,q.p.z,q.c.x,q.c.y,q.c.z,float(q.part)}) *xyz++=v;
    }
    for(auto t:m.f)for(int k:{t.a,t.b,t.c,t.mat})*tris++=k;
}
