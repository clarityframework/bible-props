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
struct T {unsigned a,b,c;V color;int mat,known;};
struct Camera {V eye,fwd,right,up,sun;float focal,age,mist;int site,evidence;};
struct Pixel {V rgb;float depth;};
static RTCDevice device=nullptr;
static RTCScene scene=nullptr;
static V* verts;
static T* tris;
extern "C" void setup(int nv,V *v,int nt,T *t){
    if(!device)device=rtcNewDevice("threads=4");
    if(scene)rtcReleaseScene(scene);
    scene=rtcNewScene(device);
    rtcSetSceneBuildQuality(scene,RTC_BUILD_QUALITY_LOW);
    verts=v;tris=t;
    auto g=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
    rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,v,0,sizeof(V),nv);
    rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,t,0,sizeof(T),nt);
    rtcCommitGeometry(g);
    rtcAttachGeometry(scene,g);
    rtcReleaseGeometry(g);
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
 float h=sat(d.z),u=atan2f(d.x,d.y);
 float haze=powf(1-h,3.8f);
 V base=mix({.075f,.247f,.527f},{1.12f,1.28f,1.366f},haze);
 float v=cloud(5.8f*u,h*22+.37f*sin(7*u));
 float toward=sat(d.dot(c.sun));
 return mix(base,{1.46f,1.52f,1.61f},fade((v-.48f)*4.75f)*.76f)*.731f+
 V{2.46f,1.88f,1.2f}*powf(toward,10);
}
static float fract(float a){return a-floorf(a);}
static float local(V p,float s){
 return field((p.x+.539f*p.y)*s,(p.z+.617f*p.y-.197f*p.x)*s);
}
static V shade(V origin,V dir,const Camera& cam,unsigned& seed,int depth,float& dist,int taps){
 RTCRayHit rh={};
 rh.ray=ray(origin,dir,81000);rh.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(scene,&rh);dist=rh.ray.tfar;
 if(rh.hit.geomID==RTC_INVALID_GEOMETRY_ID)
  return cam.evidence?V{.095f,.134f,.18f}:sky(dir,cam);
 const T& t=tris[rh.hit.primID];
 V n=V{rh.hit.Ng_x,rh.hit.Ng_y,rh.hit.Ng_z}.unit();
 if(n.dot(dir)>0)n=n*(-1);
 V p=origin+dir*dist;
 V o=p+n*max(.00054f,dist*.000009f);
 bool hill=t.mat==6,water=t.mat==5;
 V c=t.color;float age=cam.age;
 float u=local(p,.7f),v=local(p,5),l=local(p,25),grain=local(p,146);
 float ns=sat(n.dot(cam.sun)),gloss=0;
 if(water && !depth && !cam.evidence){
  float f=field(.96f*p.x+.35f*p.y,5.8f*p.y+.44f*p.x);
  float g=field(p.x*6.1f,p.y*32+f);
  V wn=V{.057f*(f-.5f)+.043f*(v-.5f),.088f*(g-.5f)+.06f*(u-.5f),1.f}.unit();
  V d=dir-wn*(2*dir.dot(wn));d.z=fabsf(d.z);
  float r=0;
  V mirrored=shade(o,d,cam,seed,1,r,1);
  float weight=.087f+.57f*powf(1-sat(-wn.dot(dir)),3.1f);
  if(cam.site==3)weight+=.189f;
  float sun=clear(o,cam.sun,1420)?1.f:.52f;
  return mix(c*sun*(.71f+.36f*f+.13f*g),mirrored,weight)+V{1,.8f,.64f}*(.765f*powf(sat(d.dot(cam.sun)),124)*sun);
 }
 if(cam.evidence){
  c=t.known?V{.041f,.543f,.577f}:V{1.f,.421f,.073f};
 }else if(hill){
  c=c*(.61f+.58f*local(p,.008f)+.21f*v);
 }else if(t.mat==0||t.mat==8||t.mat==11){
  float variation=local(p,.17f)*.21f+u*.18f+.21f*v+.17f*l+grain*.215f;
  float chips=fade((.32f-l+.12f*(grain-.5f))*5.f);
  float pits=fade((.21f-grain)*7)*fade((.45f-v)*4);
  float tint=(.58f+.859f*variation)*(1-(age*.34f+.088f)*chips-.46f*pits)*(.99f-age*.075f);
  if(t.mat==11)tint=.97f*tint+.126f*(1-age);
  c=c*tint;
  if(t.mat==8){
   float y=p.z*4.39f;
   float x=(p.x+.61f*p.y)*1.75f+floorf(y)*.5f;
   float line=min(fract(x)*1.8f,fract(y));
   c=c*(.85f+.34f*field(floorf(x)*3,floorf(y)*2));
   if(line<.056f) c=c*.7f+V{.14f,.119f,.087f};
  }
  if(cam.site==5 && t.mat==0 && n.z<.42f)c=c*.74f;
  if(cam.site==4 && t.mat==0){
   float y=p.z*.97f,x=(p.x+p.y*.51f)*.47f+floorf(y)*.5f;
   float line=min(fract(x)*1.8f,fract(y));
   c=c*(.731f+.19f*field(floorf(x)*2,floorf(y)*3));
   if(line<.026f)c=c*.71f;
   float pit=field(p.x*2.08f+p.y*.97f,p.z*2.78f);
   c=c*(1-.89f*age*fade((.159f-pit)*10));
  }
  ns=sat(ns+.078f*(l+grain-1));
 }else if(t.mat==1||t.mat==2){
  c=c*(.27f+.46f*u+.33f*l+.317f*grain+.287f*v+.13f*local(p,2));
  if(t.mat==2)c=mix(c,{.34f,.212f,.078f},.54f*fade((local(p,.21f)-.37f)*3.2f));
 }else if(t.mat==9 || t.mat==3){
  c=c*(.414f+.52f*field((p.x+.53f*p.y)*25,p.z*2.8f+v)+.36f*v+.37f*grain);
 }else if(t.mat==10){
  c=c*(.438f+.516f*l+.238f*v+.396f*grain+.46f*sat(n.z));
  ns=.47f+.51f*ns;
 }
 bool ambient=hill||clear(o,cam.sun,3000);
 float occ=1;
 if(!hill){
  float hits=0;
  for(int s=0;s<taps;s++){
   V q=randomBall(seed);
   V v0=(n+q.unit()).unit();
   if(!clear(o,v0,cam.site>=4?4.9f:2.05f))hits+=1;
  }
  occ=1-.78f*hits/taps;
 }
 V dome=V{.16f,.219f,.298f}*(.73f+.32f*n.z)+V{.072f,.052f,.038f}*(.8f-.51f*n.z);
 V sun=V{1.51f,1.18f,.825f}*((ambient?ns:0)*(.96f+.087f*age));
 V col=c*(dome*occ+sun*(.64f+.36f*occ));
 V air={.585f,.687f,.823f};
 float haze=hill?(cam.site==2?.41f:.205f):1-expf(-cam.mist*dist);
 if(hill)col=c*V{.91f,.96f,1.f}*(.59f+.16f*ns);
 if(cam.evidence)return c*(.48f+.36f*occ+.18f*(ambient?ns:0));
 return mix(col,air,haze);
}
// Single scattering of sunlit mineral dust. Integrate up to the first
// surface so a wave behind a parapet cannot reduce foreground contrast.
static V scatter(V c,V d,float end,const Camera& cam){
 if(cam.evidence || (cam.site!=3 && cam.site!=5) || cam.age<=.045f || cam.age>=.55f) return c;
 const bool pool=cam.site==3;
 float phase=fade((cam.age-.045f)*8.4f)*fade((.55f-cam.age)*8.6f);
 float step=pool?3.1f:6.8f;
 float density=0;
 for(int k=0;k<14;k++){
   float s=step*(k+.5f);
   if(s>=end+step*.5f) break;
   V q=cam.eye+d*s;
   float w=0;
   if(pool){
    float depth=fade((q.y-4.f)*.18f)*fade((23-q.y)*.17f);
    float side=fade((.328f-fabsf(cam.age-.175f-.0044f*q.x)) *6.f);
    w=depth*side*fade((12.f-q.z)*.22f)*fade((q.z+1.f)*.33f);
   }else{
    float r=sqrt(q.x*q.x+q.y*q.y*.535f);
    float start=.041f+.304f*sat(.5f+atan2f(q.x,.818f*q.y)/4.09f);
    w=fade((r-13.f)*.102f)*fade((57.f-r)*.104f)*fade((25-q.z)*.126f)*
        fade((cam.age-start+.072f)*8.6f)*fade((start+.237f-cam.age)*7.2f);
   }
   if(w>0.f){
    float swirl=field(q.x*.131f+cam.age*2.4f,(q.z+.31f*q.y)*.214f-1.8f*cam.age);
    density+=w*(.63f+.72f*swirl)*sat(.5f+(end-s)/step);
   }
 }
 float cover=1-expf(-density*(pool?.137f:.103f)*phase);
 return mix(c,V{.435f,.309f,.199f},cover);
}
static float transfer(float x){
 x=max(.0005f,x-.012f);
 return powf(sat((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f)),1/2.2f);
}
extern "C" void picture(int w,int h,int samples,int ao,Camera* cam,Pixel* rgb){
 Camera c=*cam;
 #pragma omp parallel for schedule(dynamic,3)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  unsigned s=unsigned((x+145)*87131u)^(unsigned(y+712)*183653u);
  V sum={};float near=81000;
  for(int j=0;j<samples;j++){
   float u=(x+(j+.5f)/samples-.5f*w)/w;
   float v=(.5f*h-y-fract((j*.618033989f)+.5f))/w;
   V d=(c.fwd*c.focal+c.right*u+c.up*v).unit();
   float d0;
   V lit=shade(c.eye,d,c,s,0,d0,ao);
   sum=sum+scatter(lit,d,d0,c);
   near=min(near,d0);
  }
  V q=sum*(.717f/samples);
  rgb[y*w+x]={{transfer(q.x),transfer(q.y),transfer(q.z)},near};
 }
}
