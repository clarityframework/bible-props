// Linear RGB still renderer for portable glTF geometry. Embree 4, CPU, no filters.
#include <embree4/rtcore.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

using std::min;
using std::max;
using std::sqrt;
struct V {
    float x,y,z;
    V operator+(V b) const {return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b) const {return {x-b.x,y-b.y,z-b.z};}
    V operator*(float b) const {return {x*b,y*b,z*b};}
    V operator*(V b) const {return {x*b.x,y*b.y,z*b.z};}
    float dot(V b) const {return x*b.x+y*b.y+z*b.z;}
    V cross(V b) const {return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    float len2() const {return dot(*this);}
    V unit() const {return *this*(1/sqrt(max(1.e-22f,len2())));}
};
struct Vertex {V p,n,t; float w,u,v; V color;};
struct Triangle {unsigned a,b,c,m;};
struct Light {V p; float power;};
struct Tex {
    int n,h;
    unsigned char* data;
    V operator()(float x,float y) const {
        x=(x-floorf(x))*n-.5f;
        y=(y-floorf(y))*h-.5f;
        int a=floorf(x),b=floorf(y);
        x-=a; y-=b;
        int i=a<0?n-1:a,j=b<0?h-1:b;
        int I=a+1==n?0:a+1,J=b+1==h?0:b+1;
        auto read=[&](int u,int v) {
            auto p=data+(u+v*n)*3;
            return V{float(p[0]),float(p[1]),float(p[2])};
        };
        return ((read(i,j)*(1-x)+read(I,j)*x)*(1-y)+(read(i,J)*(1-x)+read(I,J)*x)*y)*(1.f/255);
    }
};
struct Mat {int base,normal,emission;float rough,metal;};
static std::vector<Tex> tex;
extern "C" void reset(){ tex.clear(); }
static RTCDevice device=nullptr;
static RTCScene scene=nullptr;
static Vertex* verts;
static Triangle* tris;
static Mat* mats;
static Light* lights;
static int nlight;
extern "C" void texture(int n,int h,unsigned char* data){
    tex.push_back({n,h,data});
}
extern "C" void setup(int nv,Vertex* v,int nt,Triangle* t,Mat* m,int nl,Light* ls){
    if(!device) device=rtcNewDevice("threads=4");
    if(scene) rtcReleaseScene(scene);
    scene=rtcNewScene(device);
    verts=v; tris=t; mats=m; lights=ls; nlight=nl;
    auto geom=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
    rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,v,0,sizeof(Vertex),nv);
    rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,t,0,sizeof(Triangle),nt);
    rtcCommitGeometry(geom);
    rtcAttachGeometry(scene,geom);
    rtcReleaseGeometry(geom);
    rtcCommitScene(scene);
}
static RTCRay ray(V p,V d,float limit){
    return {p.x,p.y,p.z,.000003f,d.x,d.y,d.z,0,limit,~0u,0,0};
}
static bool clear(V p,V d,float limit){
    RTCRay r=ray(p,d,limit);
    rtcOccluded1(scene,&r);
    return r.tfar>=0;
}
extern "C" int visible(V* p,V* d,float limit){return clear(*p,*d,limit);}
static float rng(unsigned& seed){
    seed^=seed<<13; seed^=seed>>17; seed^=seed<<5;
    return (seed>>8)*(1.f/16777216.f);
}
static V randomBall(unsigned& s){
    return {rng(s)-.5f,rng(s)-.5f,rng(s)-.5f};
}
static V linear(V c){
    return c*c*(V{.77f,.77f,.77f}+c*.23f);
}
struct Params {
    V eye,forward,right,up,sun,key,ambient,sky;
    float lamp,fire,emission,exposure,fog,storm,glare,seconds,version;
};
// Camera, geometry, daylight and reflected environment are fixed during a take.
// Keep the first hit and its constant radiance. Shoot a fresh lamp ray every frame.
struct Sample{
    V fixed,albedo,d,origin,n,face,source;
    float shine,specpow,diffScale,specScale;
};
static std::vector<Sample> plate;
static V relight(const Sample& s){
    if(s.specpow==0)return s.fixed;
    V v=lights[0].p-s.origin;
    float energy=lights[0].power/(v.len2()+.00036f);
    v=v+s.source;
    V l=v.unit();
    float dot=s.n.dot(l);
    if(dot<=0 || s.face.dot(l)<-.045f || !clear(s.origin,l,sqrt(v.len2())))return s.fixed;
    float gloss=powf(max(0.f,s.n.dot((l-s.d).unit())),s.specpow)*s.shine*(.125f*s.specpow+.25f);
    V variable=s.albedo*s.diffScale+V{1,1,1}*(gloss*s.specScale);
    return s.fixed+variable*V{1.f,.64f,.32f}*(energy*dot);
}
static V shade(Params& l,V d,unsigned& seed,int ao,int k,int spp,Sample* rec=nullptr){
    RTCRayHit rh{};
    rh.ray=ray(l.eye,d,550.f);
    rh.hit.geomID=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene,&rh);
    if(rh.hit.geomID==RTC_INVALID_GEOMETRY_ID){
        if(rec){rec->fixed=l.sky*.12f;rec->specpow=0;}
        return l.sky*.12f;
    }
    auto& f=tris[rh.hit.primID];
    auto& a=verts[f.a]; auto& b=verts[f.b]; auto& c=verts[f.c]; auto& m=mats[f.m];
    float B=rh.hit.u,C=rh.hit.v,A=1-B-C;
    V p=l.eye+d*rh.ray.tfar;
    V face=(b.p-a.p).cross(c.p-a.p).unit();
    if(face.dot(d)>0)face=face*(-1.f);
    V n=(a.n*A+b.n*B+c.n*C).unit();
    V albedo=a.color*A+b.color*B+c.color*C;
    V emissive{};
    if(m.base>=0){
        float u=a.u*A+b.u*B+c.u*C,v=a.v*A+b.v*B+c.v*C;
        albedo=albedo*linear(tex[m.base](u,v));
        V t=a.t*A+b.t*B+c.t*C;
        t=(t-n*n.dot(t)).unit();
        V h=n.cross(t)*a.w;
        V bump=tex[m.normal](u,v)*2.f-V{1,1,1};
        n=(n*bump.z+(t*bump.x+h*bump.y)*(l.emission)).unit();
        if(m.emission>=0){
            V g=tex[m.emission](u,v);
            emissive=linear(g)*V{1.32f,.39f,.077f}*l.emission;
        }
    } else if(m.emission==-2){
        return V{1.f,.6f,.3f}*l.lamp+V{.061f,.035f,.019f};
    }
    if(n.dot(face)<0)n=n*(-1.f);
    if(n.dot(face)<.49f)n=(n+face*.73f).unit();
    V origin=p+face*.000009f;
    // Stratified cosine hemisphere. Short-range contact and open-sky visibility
    // are measured separately so that indirect light can reach covered areas.
    V x=face.cross(fabs(face.z)>.8?V{0,1,0}:V{0,0,1}).unit();
    V y=face.cross(x);
    float contact=0,openness=0;
    float jitter=rng(seed),offset=6.2831853f*rng(seed);
    for(int i=0;i<ao;i++){
        float r=(i+jitter)/ao;
        float phi=i*2.3999632f+offset;
        V v=face*sqrt(1-r)+(x*cosf(phi)+y*sinf(phi))*sqrt(r);
        RTCRayHit probe{};
        probe.ray=ray(origin,v,.26f);
        probe.hit.geomID=RTC_INVALID_GEOMETRY_ID;
        rtcIntersect1(scene,&probe);
        float z=probe.ray.tfar;
        contact+=z/(.006f+z);
        openness+=max(0.f,v.z)*min(1.f,z*3.846f);
    }
    contact/=ao;openness/=ao;
    float bounce=(.275f+.488f*openness+.106f*max(0.f,n.z)+.14f*n.dot(l.sun));
    V diffuse=l.ambient*(max(.064f,bounce)*contact*contact);
    if(l.version>.5f)diffuse=diffuse+l.ambient*((.12f+.15f*max(0.f,n.z))*contact);
    V spec{};
    float shine=.033f+.29f*m.metal;
    if(m.metal>.97f && l.version>.5f)shine=l.version>1.5f?.037f:.089f;
    float specpow=2.4f/(m.rough*m.rough);
    auto incoming=[&](V v,V radiance,float reach){
        float nl=n.dot(v);
        if(nl<=0 || face.dot(v)<-.045f || !clear(origin,v,reach))return;
        diffuse=diffuse+radiance*nl;
        float ndh=max(0.f,n.dot((v-d).unit()));
        float gloss=powf(ndh,specpow)*shine*(.125f*specpow+.25f);
        spec=spec+radiance*(gloss*nl);
    };
    if(l.key.x>0)incoming((l.sun+randomBall(seed)*l.fire).unit(),l.key,65.f);
    if(rec){
        *rec=Sample{{},albedo,d,origin,n,face,randomBall(seed)*l.lamp,shine,specpow,1.f,1.f};
    }else for(int j=0;j<nlight;j++){
        auto& ls=lights[j];
        V v=ls.p-origin;
        float e=ls.power/(v.len2()+.00036f);
        V gold{1.f,.64f,.32f};
        v=v+randomBall(seed)*l.lamp;
        incoming(v.unit(),gold*e,sqrt(v.len2()));
    }
    V reflected=albedo*diffuse+spec+emissive;
    if(l.version>.5f && m.metal<.01f && m.rough>.304f && m.rough<.306f){
        float edge=powf(1.f-std::clamp(-n.dot(d),0.f,1.f),2.17f);
        V r=d-n*(2.f*n.dot(d));
        float window=expf(-26.f*(r.x+.36f)*(r.x+.36f))*expf(-8.f*(r.y-.19f)*(r.y-.19f));
        reflected=reflected+l.sky*(.108f*window+.033f*edge);
    }
    if(m.emission>=0)reflected=reflected+V{.031f,.0015f,0}*l.emission;
    if(m.metal>.8f){
        n=(n+face*.184f).unit();
        // One reflected ray with a metal tint and softened base.
        V v=d-n*(2.f*n.dot(d));
        RTCRayHit r{};
        r.ray=ray(origin,v,18.f);
        r.hit.geomID=RTC_INVALID_GEOMETRY_ID;
        rtcIntersect1(scene,&r);
        V sky=l.sky*(.546f+.32f*v.z);
        if(l.version>.5f)sky=sky*(.56f+.34f*v.x+.5f*v.y)+l.sky*(.17f+.37f*expf(-powf(v.x+.37f,2.f)*15.f));
        if(r.hit.geomID!=RTC_INVALID_GEOMETRY_ID){
            auto& tri=tris[r.hit.primID];
            auto &u=verts[tri.a],&b=verts[tri.b],&c=verts[tri.c];
            auto& mat=mats[tri.m];
            float y=r.hit.u,z=r.hit.v,x=1-y-z;
            V alb=u.color*x+b.color*y+c.color*z;
            if(mat.base>=0)alb=alb*linear(tex[mat.base](x*u.u+y*b.u+z*c.u,x*u.v+y*b.v+z*c.v));
            sky=alb*l.ambient*(.126f+.81f*max(0.f,1.f-v.z));
        }
        float f=.53f+.31f*powf(1.f-max(0.f,-d.dot(n)),4);
        if(l.version>.5f && m.metal>.97f)f*=.411f;
        if(l.version>1.5f && m.metal>.97f){
            float rim=expf(-23.f*(v.y+.116f)*(v.y+.116f));
            float dark=std::clamp(.18f-.77f*n.x+.51f*n.y,0.f,.61f);
            sky=l.sky*(.095f+dark+.625f*rim);
        }
        if(rec){rec->diffScale=1.f-f; rec->specScale=1.36f-f;}
        reflected=reflected*(1.f-f)+sky*albedo*f+spec*.36f;
    }
    if(rec)rec->fixed=reflected;
    return reflected;
}
extern "C" void render(int w,int h,Params* params,int samples,int ao,V* out,int mode){
    if(mode==1)plate.assign(size_t(w)*h*samples,Sample{});
    auto& l=*params;
    #pragma omp parallel for schedule(dynamic,2) num_threads(4)
    for(int j=0;j<h;j++){
        for(int i=0;i<w;i++){
            unsigned seed=(j*w+i+1357u)*2654435761u;
            V sum{};
            for(int k=0;k<samples;k++){
                if(mode==2){sum=sum+relight(plate[(i+w*j)*samples+k]);continue;}
                float u=(k+rng(seed))/samples,v=fmodf(k*.618033989f+.25f+rng(seed)*.32f,1.f);
                V d=(l.forward+l.right*((i+u-w*.5f)/w)+l.up*((h*.5f-j-v)/w)).unit();
                Sample* dest=mode==1?&plate[(i+w*j)*samples+k]:nullptr;
                V result=shade(l,d,seed,ao,k,samples,dest);
                sum=sum+(dest?relight(*dest):result);
            }
            out[i+w*j]=sum*(l.exposure/samples);
        }
    }
}

extern "C" float floorHeight(V* p){
    RTCRayHit r{};
    r.ray=ray(*p,{0,0,-1},.55f);
    r.hit.geomID=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene,&r);
    return r.hit.geomID==RTC_INVALID_GEOMETRY_ID ? -999.f : p->z-r.ray.tfar;
}
extern "C" float distanceTo(V* eye,V* direction,int *tri){
    RTCRayHit h{};
    h.ray=ray(*eye,direction->unit(),549.f);
    h.hit.geomID=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene,&h);
    if(h.hit.geomID==RTC_INVALID_GEOMETRY_ID){*tri=-1;return -1.f;}
    *tri=h.hit.primID;return h.ray.tfar;
}
