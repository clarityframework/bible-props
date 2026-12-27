// Stateless sample patterns and world-space textures. CPU, 4 threads.
#include <embree4/rtcore.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
using std::min;
using std::max;
struct Vec {
    float x,y,z;
    Vec operator+(Vec b) const {return {x+b.x,y+b.y,z+b.z};}
    Vec operator-(Vec b) const {return {x-b.x,y-b.y,z-b.z};}
    Vec operator*(float s) const {return {x*s,y*s,z*s};}
    Vec operator*(Vec b) const {return {x*b.x,y*b.y,z*b.z};}
    float dot(Vec b) const {return x*b.x+y*b.y+z*b.z;}
    Vec unit() const {return *this*(1/sqrtf(max(1e-16f,dot(*this))));}
};
struct Point {Vec p,n,c;float tag;};
struct Tri {int i,j,k;};
struct Env {
    Vec eye,look,right,up,sun,key;
    float field,haze,cloud,rain,low,seed,km;
};
static RTCDevice device;
static RTCScene world;
static Point* points;
static Tri* triangles;
extern "C" void load(Point* p,int n,Tri* f,int m){
    if(!device)device=rtcNewDevice("threads=4");
    if(world)rtcReleaseScene(world);
    world=rtcNewScene(device);
    points=p;triangles=f;
    auto mesh=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
    rtcSetSharedGeometryBuffer(mesh,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,p,0,sizeof(Point),n);
    rtcSetSharedGeometryBuffer(mesh,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,f,0,sizeof(Tri),m);
    rtcCommitGeometry(mesh);
    rtcAttachGeometry(world,mesh);
    rtcReleaseGeometry(mesh);
    rtcCommitScene(world);
}
static inline float sat(float x){return max(0.f,min(1.f,x));}
static inline float frac(float x){return x-floorf(x);}
static inline float smooth(float t){t=sat(t);return t*t*(3-2*t);}
static inline float ramp(float x,float a,float b){return smooth((x-a)/(b-a));}
static inline Vec mix(Vec a,Vec b,float t){return a+(b-a)*t;}
static inline float hash(int a,int b){
    uint32_t x=uint32_t(a)*638231923u+uint32_t(b)*1276644731u;
    x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;
    return (x>>8)*(1.f/16777216.f);
}
static inline float field(float x,float y){
    int a=floorf(x),b=floorf(y);
    x=smooth(x-a);y=smooth(y-b);
    return (hash(a,b)*(1-x)+hash(a+1,b)*x)*(1-y)+(hash(a,b+1)*(1-x)+hash(a+1,b+1)*x)*y;
}
static inline float fbm(float x,float y,int n){
    float s=0,w=.547f;
    for(int i=0;i<n;i++){
        s+=w*field(x,y);
        float a=1.827f*x+.989f*y+22.31f;
        y=1.827f*y-.989f*x+12.86f;
        x=a;
        w*=.491f;
    }
    return s;
}
static inline float crack(float x,float y){
    int i=floorf(x),j=floorf(y);
    float a=2,b=2;
    for(int u=i-1;u<=i+1;u++)for(int v=j-1;v<=j+1;v++){
        float dx=x-u-hash(u,v),dy=y-v-hash(v,u+23);
        float q=dx*dx+dy*dy;
        b=min(b,max(q,a));a=min(a,q);
    }
    return (sqrtf(b)-sqrtf(a));
}
static inline RTCRay cast(Vec p,Vec d,float t){
    return {p.x,p.y,p.z,.0017f,d.x,d.y,d.z,0,t,~0u,0,0};
}
static inline bool clear(Vec p,Vec d,float t){
    auto r=cast(p,d,t);
    rtcOccluded1(world,&r);
    return r.tfar>=0;
}
static Vec horizon(const Env& e,Vec d){
    float facing=sat(d.dot(e.sun));
    return mix({.742f,.814f,.843f},{1.066f,.624f,.316f},e.low*.664f)*(1+.74f*powf(facing,7));
}
static Vec sky(const Env& e,Vec d){
    float z=max(.002f,d.z);
    Vec pale=horizon(e,d);
    float mu=sat(d.dot(e.sun));
    Vec top=mix({.074f,.246f,.495f},{.088f,.119f,.255f},.69f*e.low);
    Vec col=mix(pale,top,1-expf(-5.033f*z));
    float k=2.361f/(z+.014f);
    float x=d.x*k+e.seed*5.2f,y=d.y*k+e.seed*91;
    float s=fbm(x*.523f,y*.867f,6);
    float density=ramp(s,.718f-.392f*e.cloud,.841f-.327f*e.cloud)*ramp(z,.021f,.156f);
    if(density>0){
        float w=fbm(x*.523f+e.sun.x*.141f,y*.867f+e.sun.y*.113f,4);
        float sun=sat(.921f-1.54f*(w-.471f)+2.81f*(s-w));
        Vec silver=mix({.451f,.491f,.597f},{1.411f,1.459f,1.392f},sun);
        col=mix(col,silver*mix({1,1,1},{1.11f,.706f,.427f},e.low),density*.926f);
    }
    return col+e.key*(.413f*powf(mu,14)+.317f*powf(mu,73)+13*ramp(mu,.99992f,.99999f));
}
static inline float distanceFog(const Env& e,float t){
    return 1-expf(-.00014f*t*e.haze*6.f/e.km);
}
static Vec trace(const Env& e,Vec d,int level){
    RTCRayHit h{};
    h.ray=cast(e.eye,d,50000.f);
    h.hit.geomID=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(world,&h);
    if(h.hit.geomID==RTC_INVALID_GEOMETRY_ID)return sky(e,d);
    float t=h.ray.tfar;
    Vec p=e.eye+d*t;
    float u=h.hit.u,v=h.hit.v,w=1-u-v;
    auto f=triangles[h.hit.primID];
    auto a=points[f.i],b=points[f.j],c=points[f.k];
    Vec colour=a.c*w+b.c*u+c.c*v;
    Vec n=(a.n*w+b.n*u+c.n*v).unit();
    float fog=distanceFog(e,t);
    Vec air=horizon(e,d);
    if(a.tag==1){
        float ripple=field(p.x*.32f,p.y*1.681f)*.68f+field(p.x*.13f,p.y*.719f)*.32f;
        float fine=1-ramp(t,59,914);
        float wave=(ripple-.5f)*fine+.24f*(field(p.x*.012f,p.y*.14f)-.5f);
        Vec normal=Vec{.141f*wave,.186f*wave,1}.unit();
        Vec reflected=d-normal*(2*normal.dot(d));
        float glint=powf(sat(reflected.dot(e.sun)),149.f);
        float reflect=.033f+.24f*powf(sat(1+d.z),6);
        Vec base=mix(colour*(1.046f+wave),air*.43f,reflect);
        if(!clear(p+Vec{0,0,.03f},e.sun,700.f+258.f*wave))base=base*.821f;
        if(reflected.z>0 && !clear(p+Vec{0,0,.04f},reflected,5800.f)){
            base=base*Vec{.86f,.866f,.801f}+Vec{.023f,.014f,.006f};
        }
        return mix(base+e.key*(glint*1.41f),air,fog*(.77f+.23f*ramp(t,3500,8400)));
    }
    if(n.dot(d)>0)n=n*(-1);
    Vec face=Vec{h.hit.Ng_x,h.hit.Ng_y,h.hit.Ng_z}.unit();
    if(face.dot(d)>0)face=face*(-1);
    if(a.tag<.5f){
        float x=p.x+.463f*p.z,y=p.y-.637f*p.z;
        float boulder=field(x*.135f,y*.135f);
        float dust=field(x*.931f,y*.931f);
        float layer=field(x*.073f,p.z*.683f-.013f*y);
        float steep=sat((.96f-n.z)*2);
        float m=1+.234f*(boulder-.5f)+(.229f*(dust-.5f))*(1-ramp(t,181,759))+.32f*(layer-.5f)*steep;
        if(t<114.f){
            float tiny=field(x*6.37f,y*6.37f)-.5f;
            float small=field(x*17.6f,y*17.6f)-.5f;
            m+=(tiny*.337f+small*.294f)*(1-ramp(t,34,114));
            if(t<30.f){
                float grit=field(x*82,y*82)-.5f;
                float w=1-ramp(t,10,30);
                m+=grit*.354f*w;
                if(e.rain<.8f){
                    float dist=crack(x*5+.127f*tiny,y*5+.087f*small);
                    m-=w*(1-ramp(dist,.006f,.052f))*(1-e.rain)*.474f;
                }
                n=(n+Vec{tiny*.179f,small*.218f,grit*.073f}*w).unit();
            }
        }
        float strata=field(x*.077f+p.z*.24f,p.z*1.78f-y*.054f);
        float l=fbm(x*.426f,y*.461f,4);
        m*=1+.328f*(strata-.5f)*steep+.379f*(l-.5f)*(1-ramp(t,290,1594));
        float sharp=(1-ramp(t,210,847));
        float h1=field(x*.48f,y*.58f)-.5f;
        float h2=field(x*.99f+57,y*.91f)-.5f;
        n=(n+Vec{h1,h2,0}*(.272f*sharp+.14f*steep)).unit();
        colour=colour*m;
    }
    if(a.tag==2||a.tag==4){
        float fine=field(p.x*17+p.z*2.1f,p.y*17-p.z*9.2f)-.5f;
        float dust=fbm(p.x*2-p.z*.6f,p.y*2+p.z*1.3f,4)-.5f;
        colour=colour*(1+.29f*dust+.239f*fine*(1-ramp(t,41,173)));
    }
    Vec o=p+face*(.008f+.000021f*t);
    float cosine=max(0.f,n.dot(e.sun));
    bool shadow=cosine<.001f||!clear(o,e.sun,26000.f);
    float cover=1-.611f*ramp(fbm((p.x+31*e.seed)*.0011f,p.y*.00129f,3),.736f-e.cloud*.379f,.877f-e.cloud*.274f);
    float ao=1;
    if(t<1760.f&&level){
        float reach=min(22.f,.58f+t*.032f);
        if(!clear(o,{.73f,.23f,.61f},reach))ao-=.179f;
        if(!clear(o,{-.38f,-.647f,.631f},reach))ao-=.213f;
        if(!clear(o,{.317f,-.688f,.68f},reach*.517f))ao-=.196f;
    }
    Vec fill=mix({.363f,.439f,.54f},{.224f,.247f,.341f},e.low);
    Vec sun=e.key*(shadow?0.f:cover*(cosine*.976f+.037f));
    Vec light=sun+fill*((.511f+.476f*max(0.f,n.z))*ao);
    return mix(colour*light,air,fog);
}
static unsigned char byte(float x){
    x=max(0.f,x);
    float v=(x*(1.743f*x+.282f))/(x*(1.687f*x+.794f)+.259f);
    return (unsigned char)min(255.f,255.f*powf(sat(v),.49f)+.5f);
}
extern "C" void render(Env* env,int w,int h,int spp,int level,unsigned char* pixels){
    auto e=*env;
    #pragma omp parallel for schedule(dynamic,3) num_threads(4)
    for(int j=0;j<h;j++)for(int i=0;i<w;i++){
        Vec col{};
        for(int k=0;k<spp;k++){
            float x=i+(k+.5f)/spp-w*.5f,y=h*.5f-j-frac(.5f+.618034f*k);
            Vec d=(e.look+(e.right*x+e.up*y)*(e.field/w)).unit();
            col=col+trace(e,d,level);
        }
        col=col*(1.f/spp);
        unsigned char* p=pixels+(j*w+i)*3;
        p[0]=byte(col.x);p[1]=byte(col.y);p[2]=byte(col.z);
    }
}
