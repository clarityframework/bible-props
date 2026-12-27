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
struct Vertex {V p,n,c;float tag; V uv;};
struct Triangle {unsigned a,b,c,mat,layer,id;};
struct Light {V p,c;float power;};
struct Effect {V root;float h,tilt;int kind;};
struct Camera {V eye,fwd,right,up,sun,hue,focus;float fl,power,fill,mist,exposure,sky;int scene;};
struct Pixel {V rgb;float layer,id,depth;};
static RTCDevice device=nullptr;
static RTCScene scene=nullptr;
static Vertex* verts;
static Triangle* tris;
static Light* lights;
static int nlight;
static Effect *fx;
static int nfx;
extern "C" void setup(int nv,Vertex* v,int nt,Triangle* t,int nl,Light* ls,int nf,Effect* f){
    if(!device) device=rtcNewDevice("threads=4");
    if(scene) rtcReleaseScene(scene);
    scene=rtcNewScene(device);
    verts=v; tris=t; lights=ls; nlight=nl;fx=f;nfx=nf;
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
static float sat(float a){return std::max(0.f,std::min(1.f,a));}
static float sq(float a){return a*a;}
static float fade(float a){a=sat(a);return a*a*(3-2*a);}
static V mix(V a,V b,float x){return a+(b-a)*x;}
static float cloud(float a,float b){
    float v=0,r=.52f;
    for(int k=0;k<5;k++){
        v+=field(a,b)*r;r*=.485f;
        float x=1.81f*a+.916f*b;b=1.81f*b-.916f*a;a=x+8.13f;
    }
    return v;
}
static V sky(V d,const Camera& c){
    float h=sat(d.z),a=atan2f(d.x,d.y),v=cloud(a*5.71f,h*16);
    float ridge=.018f+.105f*cloud(6.14f*a+.315f,1.61f);
    bool night=(c.scene==0||c.scene==10);
    V lo=night?V{.085f,.18f,.35f}:V{1.563f,1.313f,.994f};
    V hi=night?V{.016f,.056f,.217f}:V{.173f,.44f,.763f};
    if(h<ridge)return (night?V{.032f,.075f,.12f}:V{.447f,.437f,.368f})*(.671f+.413f*v);
    return mix(lo,hi,fade(h*1.845f))*(.78f+.483f*v)*c.sky;
}
static float rain(V d,float depth){
    float t=0;
    for(int k=0;k<5;k++){
        float z=2.4f+3.4f*k;
        if(depth<z)continue;
        float u=(d.x-.14f*d.z+.25f*d.y)*z*6.72f+11.2f*k;
        float v=(d.z-.035f*d.y)*z*5.29f+41.7f*k;
        float r=cell(floorf(u),floorf(v));
        if(r<.522f)continue;
        float x=fabsf(u-floorf(u)-.09f-.807f*cell(floorf(u)+17,floorf(v)));
        float y=fabsf(v-floorf(v)-.5f);
        t+=fade((.023f-x)*77.f)*fade((.421f-y)*4.1f)*(r-.442f);
    }
    return t;
}
static bool lit(V p,V d,float distance,const Camera& c){
    if(c.scene!=5&&c.scene!=8&&c.scene!=2)return clear(p,d,distance);
    RTCRayHit h{};h.ray=ray(p,d,distance);
    for(int k=0;k<4;k++){
        h.hit.geomID=RTC_INVALID_GEOMETRY_ID;
        rtcIntersect1(scene,&h);
        if(h.hit.geomID==RTC_INVALID_GEOMETRY_ID)return true;
        if(tris[h.hit.primID].mat!=10&&verts[tris[h.hit.primID].a].tag!=5)return false;
        h.ray.tnear=h.ray.tfar+.0002f;h.ray.tfar=distance;
    }
    return false;
}
enum Kind {plain,wall,flooring,stone,wood,black,amber,earth,copper,flame,bloom};
static Pixel sample(V dir,const Camera& c,unsigned& seed,int pass=0){
    RTCRayHit h{};
    h.ray=ray(c.eye,dir,200.f);h.hit.geomID=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene,&h);
    bool windshield=false;
    if(c.scene==2)for(int j=0;j<4&&h.hit.geomID!=RTC_INVALID_GEOMETRY_ID;j++){
        if(verts[tris[h.hit.primID].a].tag!=5)break;
        windshield=true;
        h.ray.tnear=h.ray.tfar+.00008f;
        h.ray.tfar=200.f;h.hit.geomID=RTC_INVALID_GEOMETRY_ID;
        rtcIntersect1(scene,&h);
    }
    float depth=h.ray.tfar;
    V color;int region=2,id=-1;
    if(h.hit.geomID==RTC_INVALID_GEOMETRY_ID){
        color=sky(dir,c);
    }else{
        auto f=tris[h.hit.primID];
        auto a=verts[f.a],b=verts[f.b],cc=verts[f.c];
        region=f.layer;id=f.id;
        float u=h.hit.u,v=h.hit.v,w=1-u-v;
        V n=(a.n*w+b.n*u+cc.n*v).unit();
        V geo=V{h.hit.Ng_x,h.hit.Ng_y,h.hit.Ng_z}.unit();
        V p=c.eye+dir*depth;
        if(geo.dot(dir)>0)geo=geo*-1;
        if(n.dot(geo)<0)n=n*-1;
        if(n.dot(dir)>0)n=geo;
        V base=(a.c*w+b.c*u+cc.c*v);
        int tag=int(a.tag+.5f);
        float x=p.x+.26f*p.y,y=p.y+p.z;
        float grit=field(x*276,y*276);
        if(f.mat==wall||f.mat==stone||f.mat==flooring||f.mat==earth){
            float off=field(.86f*x,y*.73f);
            float grain=cloud(x*3.61f+24,y*4.54f);
            base=base*(.502f+.289f*off+.397f*grain+.255f*grit);
            if(f.mat==flooring||f.mat==stone||f.mat==wall){
                float side=(f.mat==wall?.326f:.571f);
                float d=(f.mat==flooring?p.y:p.z)/side+.043f*grain;
                float t=(p.x+(f.mat==wall?.35f*p.y:0))/(side*1.814f)+cell(floorf(d),id)*.83f+.033f*grain;
                float dist=min(fabsf(t-roundf(t))*1.814f,fabsf(d-roundf(d)));
                float pattern=.903f+.207f*cell(floorf(t),floorf(d));
                float relief=pattern*(.657f+.343f*fade((dist-.0021f)*66.f));
                base=base*(1+(relief-1)*(f.mat==wall?.286f:.867f));
            }
        }
        if(f.mat==wood){
            float a=field(p.x*18,p.z*3);float k=p.x+.521f*p.y+.062f*a;
            float d=k*5.81f+.069f*a;
            base=base*(.538f+.268f*field(k*326,p.z*7)+.396f*field(77*k,p.z*3.1f)+.23f*grit)*(.831f+.347f*cell(floorf(d),4));
        }
        const V uv=a.uv*w+b.uv*u+cc.uv*v;
        if(f.mat==10&&pass==0){
            // One physical reflected ray and one transmitted ray. No image filters.
            Camera rc=c;
            float cosine=fabsf(geo.dot(dir));
            bool train=c.scene==5;
            float step=(train?.0094f:.0084f)/max(.007f,cosine);
            rc.eye=p+dir*step;
            V outside=sample(dir,rc,seed,1).rgb;
            rc.eye=p+geo*.00045f;
            auto reflection=sample(dir-geo*(2.f*dir.dot(geo)),rc,seed,1);
            float r=(train?.431f:.045f)+.24f*powf(1-cosine,3.f);
            V transmission=train?V{.413f,.594f,.674f}:V{.926f,.968f,.922f};
            V image=outside*transmission*(1-r)+reflection.rgb*r;
            if(train)image=image+V{.02f,.025f,.032f}*(.56f+field(p.x*62,p.z*5));
            return {image,float(region),float(id),depth};
        }
        if(tag==1)base=base*1.061f;
        if(tag==2)base=base*(.778f+.443f*grit);
        bool glasscity=false;
        if(f.mat==8&&fabsf(geo.z)<.2f){
            float u=(fabsf(geo.x)>.6f?p.y:p.x)*1.222f;
            float v=p.z*.802f;
            float d=fabsf(u-floorf(u)-.5f),t=fabsf(v-floorf(v)-.51f);
            if(d<.289f&&t<.28f){
                float q=cell(floorf(u),floorf(v)+id);
                if(q>.613f&&(c.scene==0||c.scene==10||c.scene==2))glasscity=true;
                base=V{.063f,.172f,.205f}*(.358f+q*.43f);
            }
        }
        if(f.mat==9){
            float x=fabsf(uv.x-.5f),z=uv.z;
            if(fabsf(x-.365f)<.018f||fabsf(z-.19f)<.009f||fabsf(z-.887f)<.007f)base=base*.41f;
        }
        if(f.mat==11||f.mat==12){
            float u=uv.x, v=uv.y, sx=2*u-floorf(2*u);
            if(sx>.113f&&sx<.886f&&v>.097f&&v<.893f&&n.z>.68f&&uv.z>.61f){
                float a=v*(f.mat==11?23.86f:15.71f),t=a-floorf(a),w=sx*34,r=w-floorf(w);
                float q=cell(floorf(w),floorf(a)+id);
                if(f.mat==12&&v<.251f&&sx<.312f)base=V{.59f,.171f,.035f}*(.39f+q);
                else if(t>.04f&&t<.26f+.421f*q&&q>.131f&&r<.841f)base=base*(.041f+.246f*q);
                if(sx<.128f||sx>.863f)base=base*.42f;
            }
            if(fabsf(u-.5f)<.047f)base=base*(.36f+.641f*fade(fabsf(u-.5f)*23));
        }
        if(f.mat==13){
            base=base*(.58f+.383f*grit+.25f*field(uv.x*188,uv.z*2));
            if(uv.z>.968f&&fabsf(geo.z)<.2f)base=base*.715f;
        }
        if(f.mat==14||f.mat==16){
            float s=min(min(uv.x,1-uv.x),min(uv.y,1-uv.y));
            bool stripe=s>.071f&&s<.086f;
            if((stripe||fabsf(uv.x-.122f)<.006f)&&geo.z>.28f)base=V{.794f,.482f,.094f};
            if(uv.z<.911f&&uv.z>.08f&&uv.x>.04f&&fabsf(geo.z)<.2f)base=V{.811f,.692f,.427f}*(.78f+.349f*grit);
            if(c.scene==3&&f.mat==14&&fabsf(uv.x-.48f)<.148f&&fabsf(uv.y-.618f)<.116f&&geo.z>.1f){
                float d=fabsf(uv.x-.48f);
                if(d<.018f||(fabsf(uv.y-.657f)<.012f&&d<.092f))base=V{.988f,.66f,.172f};
            }
            base=base*(.762f+.247f*grit+.219f*cloud(x*13,y*22));
        }
        if(f.mat==15){
            float t=p.z/.083f,r=p.x/.217f+.5f*(int(floorf(t))%2);
            float edge=min((.5f-fabsf(.5f-r+floorf(r)))*2.46f,.5f-fabsf(.5f-t+floorf(t)));
            base=mix({.476f,.423f,.338f},base*(.488f+.417f*cell(floorf(r),floorf(t))+.31f*grit),fade(edge*15.f));
        }
        if(f.mat==17&&uv.x>.132f&&uv.x<.887f&&uv.y>.15f&&uv.y<.816f&&geo.z>.7f){
            float t=uv.y*12;
            if(t-floorf(t)<.16f)base=base*(.37f+.39f*field(p.x*78,p.y*3));
        }
        if(f.mat==7&&c.scene==11){
            float r=fabsf(p.x)+field(8*p.x,6*p.y)*.072f;
            if(r>1.33f)base=base*(.683f+.612f*field(15*p.x+sin(p.y*.471f),.704f*p.y));
            else if(fabsf(r-.684f)<.144f)base=base*.697f;
        }
        if(f.mat==3&&c.scene==9)base=base*V{.522f,.629f,.702f};
        V start=p+geo*.00031f;
        V key=(c.sun+randomBall(seed)*.0093f).unit();
        float l=max(0.f,n.dot(key));
        float ao=clear(start,(geo+randomBall(seed)*1.61f).unit(),.48f)?1:.361f;
        if(l<=0||!lit(start,key,200,c))l=0;
        V illum=c.hue*(c.power*l)+((c.scene==0||c.scene==10)?c.hue:V{.476f,.652f,.997f})*(c.fill*(.97f+.247f*n.z)*ao);
        V spec={};
        float gloss=tag==1?.023f:.0071f;
        for(int k=0;k<nlight;k++){
            Light a=lights[k];
            V r=a.p-start;
            float dist=sqrt(r.len2());
            if(dist>sqrt(a.power)*15.6f)continue;
            V d=r*(1/max(.00001f,dist));
            float value=a.power/(r.len2()+.086f);
            float nl=max(0.f,n.dot(d));
            V diffuse=a.c*(value*fade((15.6f-dist/sqrt(a.power))*.142f));
            float leak=.048f;
            illum=illum+diffuse*(leak*ao);
            if(nl>0&&lit(start,d,dist-.00013f,c)){
                illum=illum+diffuse*nl;
                spec=spec+diffuse*(gloss*powf(sat((d-dir).unit().dot(n)),36)*nl);
            }
        }
        color=base*illum+spec;
        if(f.mat==amber)color=color+base*(c.scene==1?.812f:1.986f);
        if(glasscity)color=V{.645f,.285f,.069f}*(.858f+.22f*grit);
        if(c.scene==9&&f.mat==earth&&pass==0&&n.z>.7f){
            Camera wet=c;wet.eye=p+geo*.00043f;
            float ripple=field(p.x*16,p.y*18)-.5f;
            V image=sample((dir-geo*(2*dir.dot(geo))+V{.087f*ripple,.057f*(grit-.5f),0}).unit(),wet,seed,1).rgb;
            color=mix(color,image,.066f+.127f*fade(2.3f*cloud(p.x*.864f,p.y*.54f)-.818f));
        }
        if(f.mat==earth&&c.scene!=9){
            color=mix(color,sky(dir,c),fade((depth-8)*.038f));
        }
        V mist=(c.scene==0||c.scene==10)?V{.022f,.065f,.135f}:V{.588f,.502f,.436f};
        color=mix(color,mist,1-expf(-c.mist*depth*.538f));
        if((c.scene!=0&&c.scene!=10)){
            float side=sat(.5f+.51f*n.z);
            color=color+base*V{.126f,.133f,.136f}*(.283f+.355f*side)*ao;
        }
    }
    if(windshield)color=color*V{.736f,.843f,.882f}+V{.014f,.021f,.026f};
    if(c.scene==9&&pass==0)color=color+V{.325f,.417f,.503f}*rain(dir,depth);
    float v=sat(1.78f-(dir-c.fwd).len2()*sq(c.fl)*4.f);
    return {color*(c.exposure*(.694f+.306f*v)),float(region),float(id),depth};
}
static float curve(float x){
    x=max(0.f,x);
    return powf(sat(x*(1.287f+.053f*x)/(1+1.235f*x)),.524f);
}
extern "C" void picture(int width,int height,int samples,const Camera& c,Pixel* output){
    #pragma omp parallel for schedule(dynamic,4)
    for(int y=0;y<height;y++)for(int x=0;x<width;x++){
        unsigned seed=(x+y*width+149)*363021623u;
        V sum{};Pixel p{};
        for(int k=0;k<samples;k++){
            float u=(x+(k==0?.5f:rng(seed))-.5f*width)/width;
            float v=(.5f*height-y-(k==0?.5f:rng(seed)))/width;
            V dir=(c.fwd*c.fl+c.right*u+c.up*v).unit();
            auto hit=sample(dir,c,seed);
            if(!k)p=hit;
            sum=sum+hit.rgb;
        }
        sum=sum*(1.f/samples);
        p.rgb=V{curve(sum.x),curve(sum.y),curve(sum.z)};
        output[x+y*width]=p;
    }
}
