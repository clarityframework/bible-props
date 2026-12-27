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
extern "C" void texture(int n,unsigned char* data){
    tex.push_back({n,data});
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
    return {p.x,p.y,p.z,.00015f,d.x,d.y,d.z,0,limit,~0u,0,0};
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
static float cell(int i,int j){
    unsigned n=i*81103u+j*109741u;
    n^=n>>16;n*=0x7feb352du;n^=n>>15;n*=0x846ca68bu;n^=n>>16;
    return (n>>8)*(1.f/16777215);
}
static float field(float a,float b){
    int i=floorf(a),j=floorf(b);
    float x=a-i,y=b-j;
    x=x*x*(3-2*x);y=y*y*(3-2*y);
    return (1-y)*(cell(i,j)*(1-x)+cell(i+1,j)*x)+y*(cell(i,j+1)*(1-x)+cell(i+1,j+1)*x);
}
static V heavens(Params& l,V d){
    float z=max(0.f,min(1.f,d.z));
    float r=sqrt(max(.0000001f,2.f-2.f*d.dot(l.sun)));
    float dip=expf(-z*7.f);
    V upper=l.glare>0? V{.082f,.122f,.216f} :l.sky*V{.278f,.532f,.791f};
    V sky=upper*(1-dip)+l.sky*(dip*1.347f);
    float x=d.x/(.107f+z),y=d.y/(.107f+z);
    float u=x*.966f+l.seconds*.048f, v=y*1.271f;
    float g=0,amp=.53f;
    for(int j=0;j<6;j++){
        g+=amp*(field(u+131.43f,v+75.56f)-.43f);
        float a=1.92f*u-.87f*v;
        v=.87f*u+1.92f*v;u=a;amp*=.575f;
    }
    float veil=std::clamp(g*(l.version>2.5f?2.48f:1.93f)+.8f*l.storm-.315f,0.f,1.f);
    float rim=std::clamp((.136f-g)*3.31f,0.f,1.f);
    V cloud=l.glare>0? V{.119f,.103f,.158f}+V{1.05f,.488f,.135f}*(rim*.784f*expf(-r*2.18f)) :
           l.sky*(.333f+.472f*rim+.225f*dip);
    if(l.version>2.5f && l.glare==0)cloud=cloud*(.629f+.36f*rim);
    if(l.version>1.5f)sky=sky*(1-veil)+cloud*veil;
    float beam=expf(-r*8.44f)+.971f*expf(-r*24.f)+4.56f*expf(-r*98.f)+(r<.012f?6.f:0.f);
    return sky+V{2.76f,1.171f,.395f}*(l.glare*beam*(1-.862f*veil));
}
// Only the nave has a static camera, room, cast and oil lamps. Cache the first
// intersection and the fixed lighting per sub-sample, keeping the entire coloured
// path to the moving sun live. The random sequence is shared with full renders.
struct Sample {
    V d,origin,n,face,albedo,base;
    float shine,spow,air,contact,bounce;
    unsigned after,solar;
    bool solid;
};
static std::vector<Sample> saved;
static V sunray(V origin,V n,V face,V albedo,V d,float shine,float specpow,unsigned& seed,Params& l){
    V v=(l.sun+randomBall(seed)*.009f).unit();
    float nl=n.dot(v);
    if(nl<=0 || face.dot(v)<-.045f)return {};
    V radiance=l.key;
    RTCRayHit hit{}; hit.ray=ray(origin,v,65.f);
    hit.hit.geomID=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene,&hit);
    if(hit.hit.geomID!=RTC_INVALID_GEOMETRY_ID){
        auto& tri=tris[hit.hit.primID];
        if(mats[tri.m].emission!=-3)return {};
        radiance=radiance*verts[tri.a].color*(l.version>1.5f?1.964f:.826f);
    }
    float ndh=max(0.f,n.dot((v-d).unit()));
    float gloss=powf(ndh,specpow)*shine*(.125f*specpow+.25f);
    return (albedo*radiance)*nl+radiance*(gloss*nl);
}
static V resample(const Sample& s,Params& l){
    if(!s.solid)return s.base;
    unsigned u=s.solar;
    V beam=sunray(s.origin,s.n,s.face,s.albedo,s.d,s.shine,s.spow,u,l);
    V amb=s.albedo*l.ambient*(max(.064f,s.bounce+.14f*s.n.dot(l.sun))*s.contact*s.contact);
    return s.base+(amb+beam)*s.air;
}
static V shade(Params& l,V d,unsigned& seed,int ao,int k,int spp,Sample* rec=nullptr){
    RTCRayHit rh{};
    rh.ray=ray(l.eye,d,550.f);
    rh.hit.geomID=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene,&rh);
    if(rh.hit.geomID==RTC_INVALID_GEOMETRY_ID){
        return heavens(l,d);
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
    if(m.emission==-3)return albedo*(l.version>1.5f?3.3f:1.3f);
    if(m.base>=0){
        float u=a.u*A+b.u*B+c.u*C,v=a.v*A+b.v*B+c.v*C;
        albedo=albedo*linear(tex[m.base](u,v));
        V t=a.t*A+b.t*B+c.t*C;
        t=(t-n*n.dot(t)).unit();
        V h=n.cross(t)*a.w;
        V bump=tex[m.normal](u,v)*2.f-V{1,1,1};
        n=(n*bump.z+(t*bump.x+h*bump.y)*(l.version>1.5f?.329f:.89f)).unit();
        if(m.emission>=0){
            V g=tex[m.emission](u,v);
            emissive=linear(g)*V{1.32f,.39f,.077f}*l.emission;
        }
    } else if(m.emission==-2){
        return V{36.f,10.7f,1.92f}*l.lamp+V{.061f,.035f,.019f};
    }
    if(n.dot(face)<0)n=n*(-1.f);
    if(n.dot(face)<.49f)n=(n+face*.73f).unit();
    V origin=p+face*.00051f;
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
        probe.ray=ray(origin,v,4.8f);
        probe.hit.geomID=RTC_INVALID_GEOMETRY_ID;
        rtcIntersect1(scene,&probe);
        float z=probe.ray.tfar;
        contact+=z/(.145f+z);
        openness+=max(0.f,v.z)*min(1.f,z*.20833f);
    }
    contact/=ao;openness/=ao;
    float bounce=(.275f+.488f*openness+.106f*max(0.f,n.z)+.14f*n.dot(l.sun));
    V diffuse=rec?V{}:l.ambient*(max(.064f,bounce)*contact*contact);
    V spec{};
    float shine=.033f+.29f*m.metal;
    float specpow=2.4f/(m.rough*m.rough);
    auto incoming=[&](V v,V radiance,float reach){
        float nl=n.dot(v);
        if(nl<=0 || face.dot(v)<-.045f)return;
        if(reach>60 && l.emission<0){
            RTCRayHit hit{}; hit.ray=ray(origin,v,reach);
            hit.hit.geomID=RTC_INVALID_GEOMETRY_ID;
            rtcIntersect1(scene,&hit);
            if(hit.hit.geomID!=RTC_INVALID_GEOMETRY_ID){
                auto& tri=tris[hit.hit.primID];
                if(mats[tri.m].emission!=-3)return;
                V transmittance=verts[tri.a].color;
                radiance=radiance*transmittance*(l.version>1.5f?1.964f:.826f);
            }
        }else if(!clear(origin,v,reach))return;
        diffuse=diffuse+radiance*nl;
        float ndh=max(0.f,n.dot((v-d).unit()));
        float gloss=powf(ndh,specpow)*shine*(.125f*specpow+.25f);
        spec=spec+radiance*(gloss*nl);
    };
    if(rec){
        *rec={d,origin,n,face,albedo,{},shine,specpow,1.f,contact,bounce-.14f*n.dot(l.sun),0,seed,true};
        randomBall(seed);
    }else if(l.key.x>0)incoming((l.sun+randomBall(seed)*.009f).unit(),l.key,65.f);
    for(int j=0;j<nlight;j++){
        auto& ls=lights[j];
        bool coal=ls.power<0;
        float energy=ls.power*(coal?-l.fire:l.lamp);
        V v=ls.p-p;
        if(energy<.0001f || v.len2()>(coal?20.f:144.f))continue;
        float e=energy/(v.len2()+(coal?.115f:.055f));
        V gold=coal?V{1,.216f,.049f}:V{1,.467f,.171f};
        diffuse=diffuse+gold*(e*.207f*contact);
        if(!coal) {
            // Approximate a broad first reflection from plaster and floor.
            float w=energy/(3.3f+v.len2());
            diffuse=diffuse+V{1,.58f,.325f}*(w*.179f*contact*contact);
        }
        v=v+randomBall(seed)*(coal?.074f:.012f);
        float dist=sqrt(v.len2());
        incoming(v.unit(),gold*e,max(.001f,dist-(coal?.052f:.018f)));
    }
    V reflected=albedo*diffuse+spec+emissive;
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
        reflected=reflected*(1.f-f)+sky*albedo*f+spec*.36f;
    }
    if(l.fog>0){
        float dist=rh.ray.tfar;
        float valley=l.fog>.004f?expf(-.0038f*(p.z+8)*(p.z+8)):0;
        float a=1.f-expf(-l.fog*max(0.f,dist-12.f)*(1.f+valley*.42f));
        V haze=l.sky*(.616f-.32f*d.z)+V{1.346f,.58f,.17f}*(l.glare*.51f*powf(max(0.f,d.dot(l.sun)),9.f));
        if(rec)rec->air=1.f-a;
        reflected=reflected*(1.f-a)+haze*a;
    }
    if(l.glare>0 && l.version>1.5f && (l.sun.z>0 || l.version<2.5f)){
        float q=powf(max(0.f,l.sun.dot(d)),38.f)*l.glare;
        reflected=reflected+V{1.047f,.318f,.079f}*((l.version>2.5f?.35f:1.f)*q*(1-expf(-rh.ray.tfar*.049f)));
    }
    return reflected;
}
extern "C" void track(int w,int h,Params* params,int samples,int ao,V* out,int first){
    auto& l=*params;
    if(first)saved.assign(size_t(w)*h*samples,Sample{});
    if(saved.size()!=size_t(w)*h*samples)return;
    #pragma omp parallel for schedule(dynamic,2) num_threads(4)
    for(int j=0;j<h;j++){
        for(int i=0;i<w;i++){
            unsigned seed=(j*w+i+1357u)*2654435761u;
            V sum{};
            for(int k=0;k<samples;k++){
                auto& s=saved[(i+w*j)*samples+k];
                if(first){
                    float u=(k+rng(seed))/samples,v=fmodf(k*.618033989f+.25f+rng(seed)*.32f,1.f);
                    V d=(l.forward+l.right*((i+u-w*.5f)/w)+l.up*((h*.5f-j-v)/w)).unit();
                    s.base=shade(l,d,seed,ao,k,samples,&s);
                    s.d=d;
                }
                sum=sum+resample(s,l);
            }
            out[i+w*j]=sum*(l.exposure/samples);
        }
    }
}
extern "C" void render(int w,int h,Params* params,int samples,int ao,V* out){
    auto& l=*params;
    #pragma omp parallel for schedule(dynamic,2) num_threads(4)
    for(int j=0;j<h;j++){
        for(int i=0;i<w;i++){
            unsigned seed=(j*w+i+1357u)*2654435761u;
            V sum{};
            for(int k=0;k<samples;k++){
                float u=(k+rng(seed))/samples,v=fmodf(k*.618033989f+.25f+rng(seed)*.32f,1.f);
                V d=(l.forward+l.right*((i+u-w*.5f)/w)+l.up*((h*.5f-j-v)/w)).unit();
                sum=sum+shade(l,d,seed,ao,k,samples);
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
