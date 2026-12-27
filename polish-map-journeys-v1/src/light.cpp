#include <algorithm>
#include <cmath>
#include <cstdint>
#include <embree4/rtcore.h>
#include <vector>
using namespace std;
struct V {
  float x, y, z;
  V operator+(V b) const { return {x + b.x, y + b.y, z + b.z}; }
  V operator-(V b) const { return {x - b.x, y - b.y, z - b.z}; }
  V operator*(V b) const { return {x * b.x, y * b.y, z * b.z}; }
  V operator*(float b) const { return {x * b, y * b, z * b}; }
  V operator/(float b) const { return (*this) * (1 / b); }
};
V cross(V a, V b) {
  return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}
float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
float length(V a) { return sqrtf(dot(a, a)); }
V unit(V a) { return a / max(1.e-12f, length(a)); }
V mix(V a, V b, float t) { return a + (b - a) * t; }
float sat(float x) { return clamp(x, 0.f, 1.f); }
float sq(float x) { return x * x; }
float fract(float x) { return x - floorf(x); }
constexpr V WHITE = {1, 1, 1};
#include <array>
struct Vertex {
  V p, n, c;
};
struct Face {
  int i, j, k;
};
int world;
const V ochre = {1.f, .602f, .197f}, ivory = {1.f, .803f, .474f};
float ease(float x) {
  x = sat(x);
  return x * x * (3 - 2 * x);
}
unsigned hash32(unsigned x) {
  x ^= x >> 16;
  x *= 0x7feb352dU;
  x ^= x >> 15;
  x *= 0x846ca68bU;
  x ^= x >> 16;
  return x;
}
float rand01(int i) { return (hash32(i) & 0xffffff) / 16777216.f; }
float lattice[256][256];
float field(float x, float y) {
  int i = floorf(x), j = floorf(y);
  float a = ease(x - i), b = ease(y - j);
  float *p = lattice[j & 255], *q = lattice[(j + 1) & 255];
  int u = i & 255, v = (i + 1) & 255;
  return (p[u] * (1 - a) + a * p[v]) * (1 - b) +
         ((1 - a) * q[u] + a * q[v]) * b;
}
float fBm(float x, float y) {
  float v = 0;
  for (int i = 0; i < 5; i++) {
    v += field(x, y) * (.5f / (1 << i));
    float a = x * 1.62f - y * 1.263f;
    y = 1.263f * x + 1.62f * y + 13.34f;
    x = a;
  }
  return v;
}
// Embree primary, solar and ambient visibility. Coordinates in metres.
RTCDevice cpu;
RTCScene scene;
struct Obj{ int k;Vertex *v;Face *f; };
vector<Obj> objects;
extern "C" void begin(int id) {
 if(!cpu){
 cpu=rtcNewDevice("threads=4");
 for(int i=0;i<256;i++)for(int j=0;j<256;j++)lattice[i][j]=rand01(256*i+j);
 }
 world=id;
 if(scene)rtcReleaseScene(scene);
 scene=rtcNewScene(cpu);objects.clear();
}
extern "C" void add(int k,int nv,Vertex*v,int nf,Face*f){
 auto mesh=rtcNewGeometry(cpu,RTC_GEOMETRY_TYPE_TRIANGLE);
 rtcSetSharedGeometryBuffer(mesh, RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,v,0,sizeof(Vertex),nv);
 rtcSetSharedGeometryBuffer(mesh, RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,f,0,sizeof(Face),nf);
 rtcCommitGeometry(mesh);rtcAttachGeometry(scene,mesh);rtcReleaseGeometry(mesh);objects.push_back({k,v,f});
}
extern "C" void ready(){rtcCommitScene(scene);}
RTCRay ray(V p,V d,float far=1e6f){return {p.x,p.y,p.z,.0006f,d.x,d.y,d.z,0,far,~0u,0,0};}
bool block(V p,V d,float far){
 auto r=ray(p,d,far);rtcOccluded1(scene,&r);return r.tfar<0;
}
V sun;
int pass;
V air(V d){
 float h=sat(.015f+d.z*3.55f);
 float cloud=fBm(10*d.x+4*d.y,49*d.z+8);
 V haze=world==2?V{1.38f,.76f,.362f}:V{1.08f,1.03f,.81f};
 V sky=mix(haze,world==2?V{.46f,.48f,.51f}:V{.155f,.41f,.58f},sqrtf(h));
 sky=mix(sky,haze,sat((cloud-.49f)*3)*.68f);
 return sky;
}
V shade(V o,V d,int seed,int bounce=0){
 RTCRayHit rh{};rh.ray=ray(o,d);rh.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(scene,&rh);
 auto hit=rh.hit;
 if(hit.geomID==RTC_INVALID_GEOMETRY_ID)return air(d);
 float t=rh.ray.tfar;
 V p=o+d*t;
 auto q=objects[hit.geomID];Face f=q.f[hit.primID];
 auto a=q.v[f.i],b=q.v[f.j],c=q.v[f.k];
 float u=hit.u,v=hit.v,w=1-u-v;
 V n=unit(a.n*w+b.n*u+c.n*v); if(dot(n,d)>0)n=n*-1;
 V base=a.c*w+b.c*u+c.c*v;
 float x=p.x,y=p.y,z=p.z;
 V lit=world==2?V{1.96f,1.03f,.34f}:V{1.96f,1.57f,1.05f};
 V amb=world==2?V{.39f,.29f,.24f}:V{.29f,.395f,.47f};
 if(q.k==1 && !bounce){
  float w1=fBm(x*1.64f,6*y+fBm(x,2*y)*2)-.49f;
  float w2=fBm(x*.52f+17,y*3.5f)-.5f;
  n=unit({.27f*w2,.36f*w1,1});
  V r=d-n*(2*dot(n,d));r.z=max(.022f,r.z);
  V ref=shade(p+V{0,0,.002},r,seed,1);
  float sheen=powf(1-sat(-dot(d,n)),4);
  float glint=powf(sat(dot(r,sun)),98);
  return mix(base*(.76f+1.35f*w2),ref,.23f+.37f*sheen)+lit*glint;
 }
 if(q.k==2){
  float grit=fBm(x*8,y*8);float beds=fBm(x*.55f+z,y*.43f);
  base=base*(.57f+grit*.53f+beds*.44f);
 }else if(q.k==3)base=base*(.88f+.22f*field(155*x+27*y,z*147));
 else if(q.k==4)base=base*(.8f+.43f*fBm(x*12+z*3,y*15+z*14));
 float phi=6.283185f*rand01(seed),r=rand01(seed+31);
 V s={cosf(phi)*sqrtf(r),sinf(phi)*sqrtf(r),sqrtf(1-r)};
 V h=p+n*max(.0009f,.00003f*t);
 float light=sat(dot(n,sun));
 if(light>0&&block(h,sun+s*.018f,2000))light=0;
 float ao=1;
 if(!bounce&&t<42){
  V a=unit(cross(n,abs(n.z)>.8f?V{1,0,0}:V{0,0,1}));V dir=a*s.x+cross(n,a)*s.y+n*s.z;
  ao=block(h,dir,.51f)?.25f:1.f;
 }
 V color=base*(amb*((.69f+.31f*n.z)*ao)+lit*light);
 float dist=max(0.f,t-9.f);float fog=1-expf(-dist*(world==0?.0013f:world==1?.00115f:.0017f));
 return mix(color,air(d)*.83f,fog);
}
float rgb(float x){
 x=max(0.f,x);
 float f=(x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f);
 return powf(sat(f),.45455f);
}
extern "C" void paint(int w,int h,int spp,V *camera,int version,unsigned char*out){
 V o=camera[0],d=unit(camera[1]-o);V side=unit(cross(d,{0,0,1})),up=cross(side,d);sun=camera[2];pass=version;float focus=w*camera[3].x/36;
 #pragma omp parallel for schedule(dynamic,2)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  V c{};int off=y*w+x;
  for(int k=0;k<spp;k++){
   float sx=(k+.5f)/spp,sy=fract(.5f+.618034f*k);
   V r=unit(d*focus+side*(x+sx-w*.5f)+up*(h*.5f-y-sy));
   c=c+shade(o,r,off*117+k*693);
  }
  c=c*(1.16f/spp);out[3*off]=roundf(255*rgb(c.x));out[3*off+1]=roundf(255*rgb(c.y));out[3*off+2]=roundf(255*rgb(c.z));
 }
}
