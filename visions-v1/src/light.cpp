// Painterly CPU ray casting of animated metric scenes. No source images.
#include <embree4/rtcore.h>
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdint>
using namespace std;
struct V{
 float x,y,z;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 V operator*(float b)const{return {x*b,y*b,z*b};}
 V operator/(float b)const{return (*this)*(1/b);}
};
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
float length(V a){return sqrtf(dot(a,a));}
V unit(V a){return a/max(1.e-12f,length(a));}
V mix(V a,V b,float t){return a+(b-a)*t;}
float sat(float x){return clamp(x,0.f,1.f);}
float sq(float x){return x*x;}
float fract(float x){return x-floorf(x);}
constexpr V WHITE={1,1,1};
#include <array>
struct Vertex{V p,n,c;};
struct Face{int i,j,k;};
struct Motion{V delta;float angle,scale;};
struct Body{int kind,count;Vertex *v;Face *f;V *positions;RTCGeometry mesh;bool ghost;float co,si;};
struct Light{V p,c;float power;};
struct Sample{V p,n,c;float r;int k,id;};
struct Lens{V eye,look;float fov;};
RTCDevice cpu;RTCScene scene;
vector<Body> set;
vector<Light> points;
float second,amount;
int world;
const V ochre={1.f,.602f,.197f}, ivory={1.f,.803f,.474f};
float ease(float x){x=sat(x);return x*x*(3-2*x);}
unsigned hash32(unsigned x){
 x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;
}
float rand01(int i){return (hash32(i)&0xffffff)/16777216.f;}
float lattice[256][256];
float field(float x,float y){
 int i=floorf(x),j=floorf(y);float a=ease(x-i),b=ease(y-j);
 float *p=lattice[j&255],*q=lattice[(j+1)&255];
 int u=i&255,v=(i+1)&255;
 return (p[u]*(1-a)+a*p[v])*(1-b)+((1-a)*q[u]+a*q[v])*b;
}
float fBm(float x,float y){
 float v=0;
 for(int i=0;i<5;i++){
    v+=field(x,y)*(.5f/(1<<i));
    float a=x*1.62f-y*1.263f;
    y=1.263f*x+1.62f*y+13.34f;x=a;
 }return v;
}
extern "C" void reset(int which){
 if(!cpu){
    cpu=rtcNewDevice("threads=4");
    for(int i=0;i<256;i++)for(int j=0;j<256;j++)lattice[i][j]=rand01(i*256+j);
 }
 world=which;
 if(scene)rtcReleaseScene(scene);
 for(auto& a:set)rtcReleaseGeometry(a.mesh);
 set.clear();scene=rtcNewScene(cpu);
 rtcSetSceneFlags(scene,RTC_SCENE_FLAG_DYNAMIC);
 rtcSetSceneBuildQuality(scene,RTC_BUILD_QUALITY_LOW);
}
extern "C" void object(int kind,int nv,Vertex *v,int nf,Face *f,int ghost){
 auto g=rtcNewGeometry(cpu,RTC_GEOMETRY_TYPE_TRIANGLE);
 rtcSetGeometryBuildQuality(g,RTC_BUILD_QUALITY_REFIT);
 V *pos=(V*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,sizeof(V),nv);
 rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,f,0,sizeof(Face),nf);
 rtcSetGeometryMask(g,ghost?4:(kind==14||kind==6||kind==18?2:1));
 rtcAttachGeometry(scene,g);set.push_back({kind,nv,v,f,pos,g,bool(ghost),1,0});
}
float swell(float x,float y){
 float u=x+.643f*sinf(.51f*y+.218f*second*.73f+.25f*x);
 float v=y+.981f*sinf(.423f*x-.137f*y)+.773f*sinf(.27f*y+.374f*x+.283f*second*.73f);
 float crest=.57f*sinf(.127f*u+1.16f*v+1.09f*second*.73f)+.438f*sinf(1.114f*v-.354f*u+.775f*second*.73f);
 float detail=.156f*sinf(.735f*u+2.314f*v+1.47f*second*.73f)+.118f*sinf(1.152f*u+4.674f*v+2.44f*second*.73f);
 return crest*(.859f+.163f*crest)+detail+.241f*sinf(.46f*v-.688f*u-.862f*second*.73f);
}
extern "C" void update(int all, Motion* transforms,float t,float a,int n,Light* ls){
 second=t;amount=a;
 points.assign(ls,ls+n);
 for(int i=0;i<(int)set.size();i++){
    Motion m=transforms[i];auto& obj=set[i];
    if(!all&&obj.kind!=17&&m.scale<0)continue;
    float c=cosf(m.angle),s=sinf(m.angle);obj.co=c;obj.si=s;
    for(int j=0;j<obj.count;j++){
        V v=obj.v[j].p;
        V p=m.delta+V{c*v.x-s*v.y,s*v.x+c*v.y,v.z}*fabsf(m.scale);
        if(obj.kind==17)p.z=swell(p.x,p.y);
        obj.positions[j]=p;
    }
    rtcUpdateGeometryBuffer(obj.mesh,RTC_BUFFER_TYPE_VERTEX,0);
    rtcCommitGeometry(obj.mesh);
 }
 rtcCommitScene(scene);
}
bool visible(V p,V d,float limit){
 RTCRay ray={p.x,p.y,p.z,.0031f,d.x,d.y,d.z,0,limit,1,0,0};
 rtcOccluded1(scene,&ray);
 return ray.tfar>0;
}
Sample trace(V o,V d,int mask=7){
 RTCRayHit r={};r.ray={o.x,o.y,o.z,.0018f,d.x,d.y,d.z,0,2000,(unsigned)mask,0,0};
 r.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(scene,&r);
 auto i=r.hit.geomID;float range=r.ray.tfar;
 Sample out={o+d*range,{},{},range,-1,-1};
 if(i==RTC_INVALID_GEOMETRY_ID)return out;
 auto& b=set[i];Face f=b.f[r.hit.primID];
 float u=r.hit.u,v=r.hit.v,w=1-u-v;
 Vertex A=b.v[f.i],B=b.v[f.j],C=b.v[f.k];
 out.c=A.c*w+B.c*u+C.c*v;
 V normal=A.n*w+B.n*u+C.n*v;
 out.n=unit({b.co*normal.x-b.si*normal.y,b.si*normal.x+b.co*normal.y,normal.z});
 if(b.kind==17){
    float x=out.p.x,y=out.p.y;
    float a=swell(x-.033f,y)-swell(x+.033f,y);
    float t=swell(x,y-.033f)-swell(x,y+.033f);
    out.n=unit({a+.009f*sinf(14*x+7*y+second),t+.007f*sinf(12*y-10*x+second),.066f});
 }
 if(dot(out.n,d)>0)out.n=out.n*(-1);
 out.k=b.kind;out.id=i;return out;
}
extern "C" int probe(V *o,V *d,float *distance){
 auto p=trace(*o,unit(*d));*distance=p.r;return p.id;
}
V sky(V p,V d){
 float x=d.x,y=d.z;
 float a=atan2f(d.x,d.y);
 float v=second;
 float h=sat(.41f+1.81f*y);
 float b=field(3.67f*a+.124f*v,y*7-1.368f);
 float f=fBm(4.38f*a+.322f*b+.089f*v,y*10+b*1.039f-.173f*v);
 float puffs=ease((f-.267f)*2.15f);
 float edge=ease((f-.382f)*6.55f)*(1-ease((f-.604f)*9));
 if(world==2){
   float lit=sq(sat(1-fabsf(a+.21f)*.88f));
   V base=mix({1.333f,.694f,.264f},{.059f,.113f,.188f},sat(h+.186f*(1-lit)));
   V storm=mix({.062f,.105f,.119f},{.018f,.017f,.025f},puffs);
   return mix(base,storm,sat(puffs+.093f)) + V{.956f,.625f,.289f}*(edge*.214f*lit);
 }
 if(world==3){
   float z=y-.179f;
   float r=sqrtf(x*x+z*z);
   float phi=1.94f*expf(-2.6f*r)+.165f*v;
   float u=x*cosf(phi)-z*sinf(phi),w=z*cosf(phi)+x*sinf(phi);
   float g=fBm(6.35f*u+2.2f,6.35f*w+.351f*f);
   float scroll=.52f+.42f*sinf(24.3f*r-1.077f*v+g*5.753f-atan2f(z,x)*3);
   float op=ease((r-.108f)*4.1f);
   V cream=mix({.766f,.461f,.183f},{.054f,.097f,.173f},sat(g+.529f*scroll));
   V cloud=mix(cream,V{.018f,.029f,.068f},sat(.6f*scroll+.584f*g));
   return mix(V{1.38f,.772f,.355f}*(.57f+amount*1.445f),cloud,op)+ivory*(edge*scroll*.108f);
 }
 if(world==0)return {.081f,.045f,.021f};
 V col=mix({.66f,.351f,.124f},{.028f,.048f,.103f},sat(.61f+.988f*y));
 return col*(.849f-.583f*puffs)+ivory*(edge*.077f);
}
V river(V p){
 float x=p.x*1.67f,y=(p.y+.806f*second)*.751f;
 float q=fBm(x+1.174f*field(1.74f*x,y),y);
 float b=.633f+.321f*sinf(4.13f*x+26*q+y*2.752f);
 return mix({1.04f,.078f,.007f},{4.63f,1.46f,.077f},sat(.44f*q+.667f*b))*(.86f+.251f*q);
}
V surface(Sample s,V d,bool secondary){
 int k=s.k;V p=s.p,n=s.n,c=s.c;
 if(k<0)return sky(p,d);
 if(k==6)return {7.f,2.86f,.32f};
 if(k==14)return V{6.18f,4.03f,1.64f}*(world==0?amount:1);
 if(k==18)return river(p);
 float flake=field(p.x*6.35f+p.y*5.121f,p.z*7.796f-p.x*.213f);
 if(k==12){
    float leaf=fBm(p.x*3.41f,p.z*3.36f);
    float crack=field(22*p.x+p.y,47*p.z);
    return mix({1.334f,.494f,.053f},{3.21f,1.676f,.235f},leaf)*(.914f+.211f*crack)*(world==0?amount:1);
 }
 if(k==4||k==7||k==9)c=c*(.742f+.393f*field(p.x*14+p.y*11,p.z*43+p.y*5)+.13f*flake);
 if(k==10){
   float coast=field(p.x*32+p.y*27+1.47f*sinf(p.z*4),p.z*9);
   c=c*(.58f+.72f*coast)*(.766f+.398f*field(p.x*12-p.z,p.z*8+p.y*3));
 }
 if(k==15||k==17){
     if(k==15)n=unit(n+V{.011f*sinf(6*p.x+4*p.y+.39f*second),.012f*sinf(11*p.y+3*p.x+.31f*second),.0f});
     V ray=d-n*(2*dot(n,d));
     V reflected=sky(p,ray);
     if(!secondary)reflected=surface(trace(p+n*.007f,ray),ray,true);
     float foam=0;
     if(k==17){
       float spray=fBm(p.x*1.638f,4.54f*p.y+1.43f*second);
       foam=ease((p.z+spray*.835f-.894f)*2.83f)*(.204f+.613f*spray);
       reflected=mix(reflected,V{.019f,.087f,.081f},.48f);
     }
     return mix(c*(k==15?.38f:.336f)+reflected*(k==15?.523f:.358f),{.516f,.548f,.527f},foam);
 }
 bool metal=k==8||k==11;
 float a=sat(.423f+.5f*n.z+.093f*n.x);
 V hemi=mix({.165f,.077f,.034f},{.329f,.407f,.533f},a);
 if(world==0)hemi=hemi*(.46f+.44f*amount);
 if(world==2)hemi=hemi*.578f;
 V col=c*hemi;
 float rim=1-fabsf(dot(d,n));
 col=col+c*ivory*(sq(rim)*(.066f+.096f*flake));
 for(Light L:points){
    V w=L.p-p;float r=length(w);
    w=w/(r+1e-7f);
    float nd=dot(w,n);float power=L.power/(.386f+r*r);
    if(nd<.003f||power<.011f)continue;
    float open=visible(p+n*.0027f,w,max(.027f,r-.068f))?1.f:0.f;
    if(world==0&&amount>.0f&&open>.0f){
       RTCRay ray={p.x,p.y,p.z,.0041f,w.x,w.y,w.z,0,max(.0042f,r-.065f),4,0,0};
       rtcOccluded1(scene,&ray);if(ray.tfar<0)open=1-amount;
    }
    float spec=metal?powf(sat(dot(unit(w-d),n)),23.f)*1.484f:.0f;
    float shine=metal?.873f+.487f*flake:1;
    col=col+L.c*c*((nd*shine+spec)*(.047f+.953f*open)*power);
 }
 if(metal)col=col+c*(.174f+.376f*flake);
 return col;
}
V veil(Sample s,V o,V d,V col){
 float q=s.r;
 if(world==2){
    float far=s.k<0?0.f:1-expf(-.0188f*max(0.f,q-14.f));
    float f=field(5*d.x+second*.092f,19*d.z+.151f*second);
    V mist={.201f,.186f,.155f};
    col=mix(col,mist,far*(.612f+.277f*f));
    // A lower drifting bank sits behind the ledge. Reduce the sparkle of
    // distant bright edges against the cloud as the crests reveal them.
    float depth=s.k<0 ? .47f : ease((q-19.f)/14.f);
    float bank=depth*(.163f+.116f*f);
    col=mix(col,V{.181f,.153f,.119f},bank);
    float spray=sq(sat(1-fabsf(d.z+.11f)*8.2f))*(.043f+.172f*f);
    col=col+mist*spray;
 }
 if(world==1||world==3||world==4||world==5){
    if(s.k>=0)col=mix(col,ivory,sat(.009f*(q-8.31f))*.345f);
    float u=d.x*6.1f+o.x*.063f, v=d.z*11.87f;
    float w=fBm(u+1.211f+.06f*second,v+.413f*sin(.696f*second+u));
    float drift=ease((w-.361f)*2.78f)*.258f;
    if(world!=3)drift*=.568f;
    if(world==3){
       float step=.043f;
       float light=0;
       for(int i=0;i<6;i++){
          float r=4.f+2.81f*i;
          if(r>q)break;
          V a=o+d*r;
          V b=V{0,6.41f,7.37f}-a;
          float dist=length(b);
          if(amount>.01f && visible(a,unit(b),dist-.1f))
             light+=step*amount*(.47f+w);
       }
       col=col+ivory*light*.667f;
    }
    col=mix(col,V{.867f,.564f,.224f},drift*sat((q-5)*.143f));
 }
 for(auto& l:points){
    V v=l.p-o;float t=dot(v,d);if(t<0||q<t-.644f)continue;
    V w=v-d*t;
    float h=dot(w,w)/(.1f+l.power*.009f);
    if(h>21)continue;
    col=col+l.c*(.55f*sat(l.power*0.26f)*expf(-1.124f*h));
 }
 return col;
}
float tint(float x){return sat((x*(2.11f*x+.054f))/(x*(2.062f*x+.741f)+.223f));}
extern "C" void paint(int W,int H,int aa,Lens* cam,float gain,unsigned char *pixels){
 V o=cam->eye,d=unit(cam->look-o),right=unit(cross(d,{0,0,1})),up=cross(right,d);
 float step=2*tanf(cam->fov*.0087266463f)/W;
 #pragma omp parallel for schedule(dynamic,5)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    V col={};
    for(int s=0;s<aa;s++){
       float u=(s+.5f)/aa,v=fract(.5f+.618034f*(s-.5f*(aa-1)));
       V ray=unit(d+right*((i+u-W*.5f)*step)+up*((H*.5f-j-v)*step));
       auto h=trace(o,ray);
       if(world==0&&h.id>=0&&set[h.id].ghost&&amount<1.0f){
            // Resolve two depths along the same ray. Light and occlusion are evaluated at each.
            auto behind=trace(o,ray,3);
            float dens=fBm(h.p.x*1.62f+.14f*second,h.p.z*1.79f-.14f*second);
            float visibility=ease(amount+(dens-.5f)*1.746f*amount*(1-amount));
            V front=veil(h,o,ray,surface(h,ray,false));
            V back=veil(behind,o,ray,surface(behind,ray,false));
            col=col+mix(back,front,visibility);
       }else col=col+veil(h,o,ray,surface(h,ray,false));
    }
    float x=float(i)/W,y=float(j)/H;
    float ground=fBm(9*x,10*y);
    float grain=.041f*(rand01(j*W+i)-.5f)+.129f*(ground-.47f);
    float vig=sat(1.086f-.928f*sq(x-.5f)-.643f*sq(y-.484f));
    col=col*((gain/aa)*vig*(1+grain));
    for(int k=0;k<3;k++){
       float a=tint((&col.x)[k]);
       pixels[(j*W+i)*3+k]=(unsigned char)(.5f+255*sat(powf(a,.4545f)+grain*.23f+.015f));
    }
 }
}
