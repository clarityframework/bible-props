// Offline ray preview of assembled geometry. Linear texture calculations, no post filter.
#include <embree4/rtcore.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
using namespace std;
namespace {
struct V {
 float x,y,z;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 V operator*(float b)const{return {x*b,y*b,z*b};}
 V operator-()const{return {-x,-y,-z};}
};
V vec(const float *p){return {p[0],p[1],p[2]};}
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
V unit(V v){return v*(1.f/sqrtf(max(1e-24f,dot(v,v))));}
V mix(V a,V b,float t){return a*(1-t)+b*t;}
float sat(float a){return clamp(a,0.f,1.f);}
float rnd(unsigned& s){s^=s<<13;s^=s>>17;s^=s<<5;return (s>>8)*5.96046448e-8f;}
struct Map{const uint8_t *p;int w,h;};
struct Mat{int c,n;float amp,rough,metal,glow;};
struct Geo{float *v;int *f;int nv,nf,first;};
struct Camera{V eye,x,y,z,sun,direct,sky,fill;float gain,haze,warm;};
struct Shot{
 RTCScene scene;
 const Geo* geo;
 const Mat* mats;
 const Map* maps;
 const V* lamp;
 int nl;
 Camera c;
 V tex(int id,float u,float v)const{
    auto&t=maps[id];
    float x=(u-floorf(u))*t.w-.5f,y=(v-floorf(v))*t.h-.5f;
    int i=floorf(x),j=floorf(y);
    float a=x-i,b=y-j;
    auto get=[&](int p,int q){
      auto k=t.p+3*(((q+t.h)%t.h)*t.w+(p+t.w)%t.w);return V{float(k[0]),float(k[1]),float(k[2])};
    };
    return mix(mix(get(i,j),get(i+1,j),a),mix(get(i,j+1),get(i+1,j+1),a),b)*(1.f/255);
 }
 RTCRay ray(V p,V d,float limit)const{
    RTCRay r{};
    r.org_x=p.x;r.org_y=p.y;r.org_z=p.z;
    r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;
    r.mask=0xffffffff;r.tnear=.00014f;r.tfar=limit;return r;
 }
 bool blocked(V p,V d,float limit)const{
    auto r=ray(p,d,limit);rtcOccluded1(scene,&r);return r.tfar<0;
 }
 V sky(V d)const{
    float l=powf(1-sat(d.z*1.23f),3);
    V clouds=mix(c.sky,V{.94f,.78f,.59f}*c.warm,l*.57f);
    return clouds+c.direct*(.29f*powf(sat(dot(d,c.sun)),18));
 }
 V shade(V d,unsigned &seed,int probes,int& id)const{
    RTCRayHit r{};
    r.ray=ray(c.eye,d,9000);r.hit.geomID=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene,&r);
    if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID){id=0;return sky(d);}
    id=1+int(r.hit.geomID);
    auto &g=geo[id-1];
    int*face=g.f+r.hit.primID*4;
    auto &m=mats[g.first+face[3]];
    auto a=g.v+face[0]*15,b=g.v+face[1]*15,h=g.v+face[2]*15;
    float p=r.hit.u,q=r.hit.v,t=1-p-q;
    auto v3=[&](int i){return vec(a+i)*t+vec(b+i)*p+vec(h+i)*q;};
    V pos=c.eye+d*r.ray.tfar;
    V n0=unit({r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z});
    V n=unit(v3(3));
    if(dot(n0,d)>0)n0=-n0;
    if(dot(n,n)<.2f)n=n0;
    if(dot(n,n0)<0)n=-n;
    V albedo=v3(8);
    if(m.c>=0||m.n>=0){
      V uv=v3(6);
      if(m.c>=0){
        V c0=tex(m.c,uv.x,uv.y);
        albedo=albedo*c0*c0;
      }
      if(m.n>=0){
        V v=v3(11);
        if(dot(v,v)<.01f){
          float s1=b[7]-a[7],s2=h[7]-a[7];
          v=(vec(b)-vec(a))*s2-(vec(h)-vec(a))*s1;
          if((b[6]-a[6])*s2<(h[6]-a[6])*s1)v=-v;
        }
        v=unit(v-n*dot(v,n));
        V w=cross(n,v)*(a[14]<0?-1.f:1.f);
        V bump=tex(m.n,uv.x,uv.y)*2.f-V{1,1,1};
        n=unit(n*max(.45f,bump.z)+(v*bump.x+w*bump.y)*min(m.amp,1.4f));
      }
    }
    V origin=pos+n0*max(.00039f,.0000013f*r.ray.tfar);
    V u=unit(cross(n0,abs(n0.z)>.82f?V{1,0,0}:V{0,0,1})),v=cross(n0,u);
    float access=0,phase=rnd(seed);
    for(int k=0;k<probes;k++){
      float a0=6.2831853f*(phase+.618034f*k);
      float z=sqrtf((k+rnd(seed))/probes);
      V dome=(u*cosf(a0)+v*sinf(a0))*sqrtf(1-z*z)+n0*z;
      float limit=k%3==0?.14f:(k%3==1?1.13f:4.5f);
      if(!blocked(origin,dome,limit))access+=1;
    }
    float ao=access/max(probes,1);
    V result=albedo*c.fill*(.21f+.79f*ao)*(.86f+.17f*n.z+.083f*dot(n,c.sun));
    auto light=[&](V l,V strength,float len){
      float face=sat(dot(n,l));
      if(face<.0001f||dot(n0,l)<-.01f)return;
      if(blocked(origin,l,len))return;
      float shine=powf(sat(dot(n,unit(l-d))),10.f+110.f*(1-m.rough));
      V spec=mix(V{.036,.035,.032},albedo,m.metal)*((1-m.rough)*2.25f+.25f);
      result=result+strength*(albedo*(1-.5f*m.metal)+spec*shine)*face;
    };
    light(unit(c.sun+u*((rnd(seed)-.5f)*.0075f)+v*((rnd(seed)-.5f)*.0075f)),c.direct,5000.f);
    for(int j=0;j<nl;j++){
      V dp=lamp[j]-origin;
      float ds=dot(dp,dp);if(ds>31)continue;
      float dist=sqrtf(ds);
      light(unit(dp),V{1,.539f,.226f}*(c.warm/(.064f+ds)),max(.001f,dist-.078f));
    }
    if(m.glow>0)result=result+albedo*m.glow;
    return mix(result,sky(d),1-expf(-c.haze*r.ray.tfar));
 }
};
uint8_t channel(float x){
    x=max(0.f,x);
    x=(x*(1.63f*x+.191f))/(x*(1.54f*x+.86f)+.18f);
    return uint8_t(255*powf(sat(x),.45455f)+.5f);
}
}
extern "C" int render(int n,const Geo *g,const Mat*m,const Map*t,int nl,const V*lamp,float*cam,int w,int h,int aa,int ao,uint8_t*out,uint16_t*ids){
 auto dev=rtcNewDevice("threads=4");
 if(!dev)return 1;
 auto scene=rtcNewScene(dev);
 for(int i=0;i<n;i++){
    auto mesh=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);
    rtcSetSharedGeometryBuffer(mesh,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,g[i].v,0,60,g[i].nv);
    rtcSetSharedGeometryBuffer(mesh,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,g[i].f,0,16,g[i].nf);
    rtcCommitGeometry(mesh);rtcAttachGeometryByID(scene,mesh,i);rtcReleaseGeometry(mesh);
 }
 rtcCommitScene(scene);
 Camera c={vec(cam),vec(cam+3),vec(cam+6),vec(cam+9),unit(vec(cam+12)),vec(cam+15),vec(cam+18),vec(cam+21),cam[24],cam[25],cam[26]};
 Shot s={scene,g,m,t,lamp,nl,c};
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
    int index=x+y*w;
    unsigned seed=(index+18313u)*2654435761u;
    V col{};int id=0;
    for(int i=0;i<aa;i++){
       float dx=(i+.5f)/aa,dy=fmodf((i+.5f)*.618034f,.999f);
       auto d=unit(c.z+c.x*(2*(x+dx)/w-1)+c.y*((h-2*(y+dy))/w));
       col=col+s.shade(d,seed,ao,id);
       if(i==0)ids[index]=id;
    }
    col=col*(c.gain/aa);
    out[3*index]=channel(col.x);out[3*index+1]=channel(col.y);out[3*index+2]=channel(col.z);
 }
 int err=int(rtcGetDeviceError(dev));
 rtcReleaseScene(scene);rtcReleaseDevice(dev);return err;
}
