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
    int n;
    unsigned char* data;
    V operator()(float x,float y) const {
        x=(x-floorf(x))*n-.5f;
        y=(y-floorf(y))*n-.5f;
        int a=floorf(x),b=floorf(y);
        x-=a; y-=b;
        int i=a<0?n-1:a,j=b<0?n-1:b;
        int I=a+1==n?0:a+1,J=b+1==n?0:b+1;
        auto read=[&](int u,int v) {
            auto p=data+(u+v*n)*3;
            return V{float(p[0]),float(p[1]),float(p[2])};
        };
        return ((read(i,j)*(1-x)+read(I,j)*x)*(1-y)+(read(i,J)*(1-x)+read(I,J)*x)*y)*(1.f/255);
    }
};
struct Mat {int base,normal,tag;float rough,metal;};
static std::vector<Tex> tex;
static RTCDevice device=nullptr;
static RTCScene scene=nullptr,leaves=nullptr;
static Vertex* verts;
static Triangle* tris;
static Mat* mats;
static std::vector<V> motion;
static int first;
struct Cache {V base,contrib,pos,line;float reach;};
static V eye0;
static std::vector<Cache> pixels;
static int ww,hh;
extern "C" void reset_textures(){tex.clear();}
extern "C" void texture(int n,unsigned char* data){tex.push_back({n,data});}
static RTCScene attach(int nv,void* buf,size_t step,int n,Triangle* f){
    auto s=rtcNewScene(device);
    auto g=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
    rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,buf,0,step,nv);
    rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,f,0,sizeof(Triangle),n);
    rtcCommitGeometry(g);
    rtcAttachGeometry(s,g);
    rtcReleaseGeometry(g);
    rtcCommitScene(s);
    return s;
}
extern "C" void setup(int nv,Vertex* v,int nt,Triangle* t,Mat* m,int stop,int vi){
    if(!device)device=rtcNewDevice("threads=4");
    if(scene){rtcReleaseScene(scene);rtcReleaseScene(leaves);}
    verts=v;tris=t;mats=m;first=vi;
    scene=attach(nv,v,sizeof(Vertex),stop,t);
    motion.resize(nv+1);
    for(int j=first;j<nv;j++)motion[j]=v[j].p;
    leaves=attach(nv,motion.data(),sizeof(V),nt-stop,t+stop);
}
static RTCRay ray(V p,V d,float limit){
    return {p.x,p.y,p.z,.00015f,d.x,d.y,d.z,0,limit,~0u,0,0};
}
static bool clear(RTCScene s,V p,V d,float limit){
    RTCRay r=ray(p,d,limit);
    rtcOccluded1(s,&r);
    return r.tfar>=0;
}
extern "C" int visible(V* p,V* d,float limit){return clear(scene,*p,*d,limit);}
static float rng(unsigned& seed){
    seed^=seed<<13; seed^=seed>>17; seed^=seed<<5;
    return (seed>>8)*(1.f/16777216.f);
}
static V randomBall(unsigned& s){return {rng(s)-.5f,rng(s)-.5f,rng(s)-.5f};}
static V linear(V c){return c*c*(V{.77f,.77f,.77f}+c*.23f);}
static const V key=V{-1,.213f,.516f}.unit();
struct Params {V eye,forward,right,up;};
static V sky(int h,V d){
    V colors[]={{.023f,.042f,.068f},{.0001f,.00013f,.00017f},{.778f,.976f,1.19f},{.101f,.148f,.229f}};
    return colors[h]*(1.14f-.53f*d.z);
}
static V trace(V eye,V d,int h,unsigned& seed,int ao,int depth,V& direct,V& surf,float* opening=nullptr){
    RTCRayHit rh{};
    rh.ray=ray(eye,d,76.f);
    rh.hit.geomID=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene,&rh);
    V p=eye+d*rh.ray.tfar;
    if(opening&&p.x<-4.789f)*opening=rh.ray.tfar;
    else if((p.x<-4.77f||eye.x<-4.77f)&&!clear(leaves,eye,d,rh.ray.tfar))
        return sky(h,d)*(h==2?V{.041f,.063f,.036f}:V{.157f,.254f,.129f});
    if(rh.hit.geomID==RTC_INVALID_GEOMETRY_ID)return sky(h,d);
    auto& f=tris[rh.hit.primID];
    auto& a=verts[f.a];auto& b=verts[f.b];auto& c=verts[f.c];auto& m=mats[f.m];
    float B=rh.hit.u,C=rh.hit.v,A=1-B-C;
    V face=(b.p-a.p).cross(c.p-a.p).unit();
    if(face.dot(d)>0)face=face*(-1.f);
    V n=(a.n*A+b.n*B+c.n*C).unit();
    V albedo=a.color*A+b.color*B+c.color*C;
    if(m.base>=0){
        float u=a.u*A+b.u*B+c.u*C,v=a.v*A+b.v*B+c.v*C;
        albedo=albedo*linear(tex[m.base](u,v));
        V t=a.t*A+b.t*B+c.t*C;
        t=(t-n*n.dot(t)).unit();
        V delta=tex[m.normal](u,v)*2.f-V{1,1,1};
        n=(n*delta.z+(t*delta.x+n.cross(t)*(delta.y*a.w))*.81f).unit();
    }
    if(n.dot(face)<0)n=n*(-1.f);
    if(n.dot(face)<.47f)n=(n+face*.73f).unit();
    V origin=p+face*.00046f;
    if(m.tag==4&&h==3)return V{4.9f,3.179f,1.46f};
    if(m.tag==5&&h==1)return V{2.f,3.47f,6.1f};
    if(m.tag==3){
        return albedo*sky(h,d)*(h==2?1.432f:.55f);
    }
    V x=face.cross(fabs(face.z)>.8?V{0,1,0}:V{0,0,1}).unit();
    V y=face.cross(x);
    float contact=0,openness=0;
    float jitter=rng(seed),offset=6.2831853f*rng(seed);
    for(int i=0;i<ao;i++){
        float r=(i+jitter)/ao,phi=i*2.3999632f+offset;
        V v=face*sqrt(1-r)+(x*cosf(phi)+y*sinf(phi))*sqrt(r);
        RTCRayHit probe{};
        probe.ray=ray(origin,v,3.75f);
        probe.hit.geomID=RTC_INVALID_GEOMETRY_ID;
        rtcIntersect1(scene,&probe);
        float z=probe.ray.tfar;
        contact+=z/(.157f+z);
        openness+=max(0.f,v.z)*min(1.f,z*.267f);
    }
    contact/=ao;openness/=ao;
    float occlusion=contact*contact;
    float bounce=(.52f+.59f*openness+.18f*max(0.f,n.z));
    V fill[]={{.089f,.121f,.172f},{.0076f,.0124f,.019f},{.419f,.509f,.632f},{.158f,.124f,.097f}};
    V color=albedo*fill[h]*(occlusion*bounce);
    auto shade=[&](V v,V energy){
        float ndh=max(0.f,n.dot((v-d).unit()));
        float exponent=2.7f/(m.rough*m.rough);
        float spec=powf(ndh,exponent)*(.029f+.39f*m.metal)*(.125f*exponent+.25f);
        return (albedo+V{spec,spec,spec})*energy*max(0.f,n.dot(v));
    };
    if(h==0){
        V toward=key+randomBall(seed)*.013f;
        if(face.dot(key)>-.12f && p.x>-4.78f && clear(scene,origin,toward,(p.x+7.16f)/(-toward.x))){
            direct=shade(toward,V{1.f,1.26f,1.64f});
            surf=origin;
        }
        color=color+albedo*V{.041f,.051f,.066f}*(occlusion*max(0.f,n.dot(key))*.92f);
    }
    auto light=[&](V q,V tint,float energy,float radius,float indirect){
        V delta=q-p;
        float e=energy/(delta.len2()+radius*radius);
        V dir=(delta+randomBall(seed)*radius*.42f).unit();
        color=color+albedo*tint*(e*indirect*occlusion);
        if(n.dot(dir)>0 && clear(scene,origin,dir,max(.001f,sqrt(delta.len2())-radius*.25f)))
            color=color+shade(dir,tint*e);
    };
    if(h==1){
        // Illumination from the display reflected by the oak and the exposed lip.
        V cold={.477f,.713f,1.f};
        light({-1.638f,1.328f,.654f},cold,.018f,.067f,.149f);
        light({-1.736f,1.415f,.643f},cold,.012f,.049f,.082f);
        light({-1.923f,1.424f,.702f},cold,.022f,.247f,.086f);
    }else if(h==2){
        if(p.x>1.31f&&p.y>-2.58f&&p.y<2.35f){
            light({2.61f,2.19f,1.84f},{.726f,.86f,1.f},.51f,.67f,.134f);
            light({3.55f,2.19f,1.64f},{.726f,.86f,1.f},.64f,.61f,.13f);
        }
        V k=V{-.35f,-.89f,.94f}.unit();
        if(clear(scene,origin,k,30.f))color=color+shade(k,V{.286f,.321f,.398f});
    }else if(h==3){
        light({.12f,-.826f,2.341f},{1,.694f,.349f},1.741f,.294f,.247f);
    }
    if(m.tag==1||m.tag==2){
        float edge=powf(max(0.f,1-fabsf(n.dot(d))),3.f);
        float alpha=m.tag==2?.514f+.32f*edge:.082f+.741f*edge;
        V next=sky(h,d)*.3f;
        if(depth<4){
            V ignore{},ignore2{};
            next=trace(p+d*.00074f,d,h,seed,max(2,ao/2),depth+1,ignore,ignore2);
            if(ignore.len2()>0&&clear(leaves,ignore2,key,21))next=next+ignore;
        }
        if(m.tag==1)color=color+sky(h,d)*(.26f+.94f*edge);
        if(m.tag==2&&h==0)color=color+albedo*V{.131f,.161f,.225f};
        color=color*alpha+next*(1-alpha);
        direct=direct*alpha;
    }
    return color;
}
extern "C" void render(int w,int h,Params* params,int samples,int ao,V* out,int hour,int bake){
    auto& l=*params;
    ww=w;hh=h;eye0=l.eye;
    if(bake)pixels.resize(w*h);
    #pragma omp parallel for schedule(dynamic,3) num_threads(4)
    for(int j=0;j<h;j++){
        for(int i=0;i<w;i++){
            unsigned seed=(j*w+i+1357u)*2654435761u;
            V sum{},contrib{},unshadowed{},pos{};
            float inv=1.f/samples;
            V line{};float reach=0;
            for(int k=0;k<samples;k++){
                float u=(k+rng(seed))/samples,v=fmodf(k*.618033989f+.25f+rng(seed)*.32f,1.f);
                V d=(l.forward+l.right*((i+u-w*.5f)/w)+l.up*((h*.5f-j-v)/w)).unit();
                V add{},hit{};
                float extent=0;
                V base=trace(l.eye,d,hour,seed,ao,0,add,hit,bake?&extent:nullptr);
                if(k==samples/2){line=d;reach=extent;}
                sum=sum+base;
                if(add.len2()>0){
                    contrib=contrib+add;
                    pos=hit;
                    if(clear(leaves,hit,key+randomBall(seed)*.019f,24))unshadowed=unshadowed+add;
                }
            }
            if(bake)pixels[i+w*j]={sum*inv,contrib*inv,pos,line,reach};
            out[i+w*j]=(sum+unshadowed)*inv;
        }
    }
}
extern "C" void frame(float seconds,V* out){
    float phase=1.570796327f*seconds;
    for(size_t i=first;i+1<motion.size();i++){
        auto p=verts[i].p;
        float h=max(.074f,p.z-.24f);
        float a=sinf(phase+.48f*p.z+.51f*p.y);
        float b=cosf(phase*2+.8f*p.y+.51f*p.x);
        motion[i]=p+V{.011f*b,.043f*a+.006f*b,.019f*b+.006f*a}*h;
    }
    auto g=rtcGetGeometry(leaves,0);
    rtcUpdateGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0);
    rtcCommitGeometry(g);
    rtcCommitScene(leaves);
    #pragma omp parallel for schedule(static) num_threads(4)
    for(int i=0;i<ww*hh;i++){
        const auto& c=pixels[i];
        float visible=0;
        if(c.contrib.len2()>0){
            for(int k=0;k<12;k++){
                float a=k*2.39996f;
                float r=.0097f*sqrt((k+.5f)/12.f);
                V d=key+V{0,cosf(a)*r,sinf(a)*r};
                visible+=clear(leaves,c.pos,d,24.f);
            }
        }
        out[i]=c.base+c.contrib*(visible/12.f);
        if(c.reach>0&&!clear(leaves,eye0,c.line,c.reach))
            out[i]=sky(0,c.line)*V{.157f,.254f,.129f};
    }
}
