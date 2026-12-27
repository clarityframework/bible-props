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
    bool night=c.scene==6;
    V lo=night?V{.085f,.18f,.35f}:V{1.563f,1.313f,.994f};
    V hi=night?V{.016f,.056f,.217f}:V{.173f,.44f,.763f};
    if(h<ridge)return (night?V{.032f,.075f,.12f}:V{.447f,.437f,.368f})*(.671f+.413f*v);
    return mix(lo,hi,fade(h*1.845f))*(.78f+.483f*v)*c.sky;
}
static V volume(V color,V ori,V dir,float depth,const Effect& f,unsigned& seed){
    V root=f.root,mid=root+V{0,0,f.h*.47f};
    float near=(mid-ori).dot(dir);
    if(near<0||near-f.h>depth)return color;
    V off=ori+dir*near-mid;
    if(off.len2()>sq(f.h*2.6f))return color;
    if(f.kind==0){
        float dt=f.h*.021f;
        for(float s=min(depth,near+f.h)-rng(seed)*dt;s>near-f.h;s-=dt){
            V p=(ori+dir*s-root)*(1.f/f.h);
            float h=p.z;
            if(h<0||h>1)continue;
            float r=.022f+.105f*h;
            p.x-=f.tilt*h*h+.028f*sinf(h*14)+.013f*sinf(h*37);
            p.y-=.046f*sinf(h*10);
            float a=(sq(p.x)+sq(p.y))/sq(r);
            if(a>4)continue;
            float v=cloud(p.x*18+p.y*26,h*12+p.y*11+2);
            float d=expf(-a*1.2f)*fade((1-h)*2.1f)*fade(v*3-.71f);
            color=mix(color,{.304f,.465f,.681f},sat(d*(.144f+.1f*v)));
        }
        return color;
    }
    bool wood=f.kind==1,torch=f.kind==2;
    float radius=wood?.226f:torch?.119f:.119f;
    float dt=f.h*.052f;
    float glare=expf(-off.len2()/sq(f.h*(wood?.657f:1.12f)));
    if(near<depth)color=color+V{1,.31f,.035f}*(glare*(wood?.087f:.125f));
    if(off.len2()>sq(f.h*.882f))return color;
    for(float s=min(depth,near+f.h*.642f)-dt*rng(seed);s>near-f.h*.687f;s-=dt){
        V p=(ori+dir*s-root)*(1/f.h);
        float h=p.z;
        if(h<-.038f||h>1)continue;
        p.x-=h*h*f.tilt;
        float heat;
        if(wood||torch){
            p.x+=.061f*sinf(11*h+p.y*13+.47f)-.017f*sinf(34*h+4*p.y);
            float a=cloud(p.x*6.8f+p.y*3.4f+8.1f,h*3.78f+p.y*5);
            p.y+=.055f*sinf(h*19+p.x*17);
            float r=(radius*(1-h)+.024f);
            heat=fade(1.169f-1.07f*(sq(p.x)+sq(p.y))/sq(r)+2.995f*(a-.501f)-h*.682f);
        }else{
            float r=radius*(1-h)*(.591f+.676f*fade(h*6.21f));
            heat=fade(1.582f-1.646f*(sq(p.x)+sq(p.y))/max(.00001f,sq(r)));
        }
        if(heat>0){
            float t=heat*(1-.68f*h);
            V e=V{5.376f,2.416f*t+.21f,.03f+1.515f*t*t}*(1.11f-h);
            color=mix(color,e,sat(heat*.728f));
        }
    }
    return color;
}
enum Kind {plain,wall,flooring,stone,wood,black,amber,earth,copper,flame,bloom};
static Pixel sample(V dir,const Camera& c,unsigned& seed){
    RTCRayHit h{};
    h.ray=ray(c.eye,dir,200.f);h.hit.geomID=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene,&h);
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
        if(tag==5)base=base*1.185f;
        const V uv=a.uv*w+b.uv*u+cc.uv*v;
        if(tag==1)base=base*1.113f;
        if(tag==2)base=base*(.828f+.3f*grit);
        if(tag==6)base=V{1.41f,1.246f,.963f};
        if(f.mat==8){
            base=base*(.786f+.162f*grit+.255f*field(p.x*3+p.y*4,p.z*97));
        }
        if(f.mat==11||f.mat==12||f.mat==13||f.mat==14||f.mat==20){
            bool open=f.mat==11||f.mat==12;
            float u=uv.x,v=f.mat==14?1-uv.z:uv.y;
            float sx=open?(2*u-floorf(2*u)):u;
            float b=min(min(u,1-u),min(v,1-v));
            if(f.mat==13){
                float charred=b+.148f*cloud(u*9+1,v*12)+.089f*field(u*3,v*5)+.051f*(1-u);
                base=mix({.018f,.012f,.011f},mix({.285f,.072f,.009f},base,fade((charred-.218f)*16)),fade((charred-.194f)*24));
                base=base*(.751f+.387f*grit+.176f*field(61*u,55*v));
            }
            if(f.mat==20){
                float fold=fabsf(fabsf(u-.5f)*1.361f-(.683f-v));
                base=base*((fold<.011f||fabsf(v-.818f)<.012f)?.395f:.86f+v*.143f);
            }else if(sx>.121f&&sx<.877f&&v>.117f&&v<.878f&&(f.mat==14||n.z>.88f)&&(uv.z>.721f||!open)){
                float line=(v-.131f)*(f.mat==14?26.5f:16.2f);
                float y=line-floorf(line),r=sx*(f.mat==14?34:27);
                float d=r-floorf(r);
                float freq=cell(floorf(r),floorf(line)+id);
                if(f.mat==14 && v<.215f)base=base*(.057f+.527f*field(u*32,v*112));
                else if(sx<.281f&&v<.294f&&f.mat!=13)base=mix({.497f,.089f,.029f},{.732f,.374f,.068f},field(36*u,42*v));
                else if(y>=.074f&&y<.357f+.373f*freq&&freq>.143f&&d<.857f)base=base*(.032f+.217f*freq);
                if(v>.86f||sx>.867f)base=base*.48f;
            }
            if(open&&fabsf(u-.5f)<.042f)base=base*(.267f+.732f*fade(fabsf(u-.5f)*24));
        }
        if(f.mat==15&&fabsf(geo.z)<.2f){
            float u=uv.x,v=uv.z;
            if(u>.132f&&u<.884f&&v>.31f&&v<.941f){
                float t=v*15.0f;t-=floorf(t);
                float s=u*12;s-=floorf(s);
                float r=fabsf(.5f-s);
                if(t>.103f&&t<.814f&&(fabsf(.31f*t-r)<.056f||fabsf(t-.561f)<.06f&&r<.18f))
                    base=base*(t<.55f?.206f:1.371f);
            }
            base=base*(.73f+.513f*grit);
        }
        if(f.mat==16){
            float t=uv.z*5.f;
            float rim=fabsf(t-roundf(t));
            if(rim<.061f||fabsf(uv.x-.5f)>.476f)base=base*.67f;
            base=base*(.79f+.21f*cloud(x*4,y*6));
        }
        if(f.mat==17){
            float d=min(min(uv.x,1-uv.x),min(uv.y,1-uv.y));
            if((d>.075f&&d<.094f)||fabsf(uv.x-.5f)+fabsf(uv.y-.5f)<.149f)base=V{.814f,.451f,.083f};
            if(n.z<.2f&&uv.z>.134f&&uv.z<.863f)base=V{.632f,.47f,.263f};
        }
        if(f.mat==18)base=base*(abs(uv.x-uv.y)<.16f||abs(1-uv.x-uv.y)<.123f?1.f:.31f);
        if(f.mat==21||f.mat==22)base=base*(.671f+.34f*grit+.215f*field(x*20,y*83));
        V start=p+geo*.00031f;
        V key=(c.sun+randomBall(seed)*.0093f).unit();
        float l=max(0.f,n.dot(key));
        float ao=clear(start,(geo+randomBall(seed)*1.61f).unit(),.48f)?1:.361f;
        if(l<=0||!clear(start,key,200))l=0;
        V illum=c.hue*(c.power*l)+(c.scene==6?c.hue:V{.476f,.652f,.997f})*(c.fill*(.97f+.247f*n.z)*ao);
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
            if(nl>0&&clear(start,d,dist-.00013f)){
                illum=illum+diffuse*nl;
                spec=spec+diffuse*(gloss*powf(sat((d-dir).unit().dot(n)),36)*nl);
            }
        }
        color=base*illum+spec;
        if(f.mat==earth){
            color=mix(color,sky(dir,c),fade((depth-8)*.038f));
        }
        V mist=c.scene==6?V{.022f,.065f,.135f}:V{.588f,.502f,.436f};
        color=mix(color,mist,1-expf(-c.mist*depth*.538f));
        if(c.scene!=6){
            float side=sat(.5f+.51f*n.z);
            color=color+base*V{.126f,.133f,.136f}*(.283f+.355f*side)*ao;
        }
    }
    for(int k=0;k<nfx;k++)color=volume(color,c.eye,dir,depth,fx[k],seed);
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
