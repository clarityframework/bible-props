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
float noise(float x,float y){
    int a=int(floorf(x)),b=int(floorf(y));
    auto corner=[](unsigned i,unsigned j){
        unsigned h=0x8da6b343u*i+0xd8163841u*j;
        h=(h^(h>>15))*0x5bd1e995u;h^=h>>13;
        return (h>>8)*5.96046448e-8f;
    };
    x-=a;y-=b;x=x*x*(3-2*x);y=y*y*(3-2*y);
    return ((1-x)*corner(a,b)+x*corner(a+1,b))*(1-y)+((1-x)*corner(a,b+1)+x*corner(a+1,b+1))*y;
}
float ridge(float x,float y){
   return .54f*noise(x,y)+.265f*noise(2.1f*x,2.3f*y)+.134f*noise(x*4.7f,y*4.4f)+.061f*noise(x*10,y*9);
}
struct Map{const uint8_t *p;int w,h;};
struct Mat{int c,n;float amp,rough,metal,glow;int type;};
struct Geo{float *v;int *f;int nv,nf,first;};
struct Camera{V eye,x,y,z,sun,direct,sky,fill;float gain,haze,warm,seconds;};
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
    bool wet=c.haze>=.004f;
    float height=.11f+max(0.f,d.z),a=sat(dot(d,c.sun));
    float t=sat(1-d.z*1.44f),h=t*t*(2-t);
    float billow=ridge(12+2.3f*d.x/height,3.8f*d.y/height);
    V horizon=wet?V{.335,.428,.517}:V{.815,.785,.687};
    if(c.warm>.105f&&!wet)horizon={1.86f,.723f,.298f};
    V lit=mix(c.sky,horizon,h);
    if(wet)lit=lit*(.28f+billow*billow*1.15f)+c.direct*(powf(a,9)*billow*.64f);
    else{
     float edge=sat((billow-.51f)*5.4f);
     lit=mix(lit,(V{.75f,.69f,.615f}+c.direct*.26f)*(.72f+billow*.61f),edge*(.78f-.64f*h));
     lit=lit+c.direct*(.265f*powf(a,13)+.539f*powf(a,139)+.79f*powf(a,2119)+5.4f*powf(a,51870));
    }
    return lit;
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
    float s=pos.x+.758f*pos.y,tv=pos.z+.313f*pos.y;
    float fine=noise(s*231,tv*225);
    if(m.type==1){
      float a=pos.x*.98f,b=pos.y*1.85f;
      float g=ridge(a*2.23f,b*3.16f)-.5f;
      n=unit(n+V{g*.41f,(noise(a*4.3f,b*6.4f)-.5f)*.263f,.04f});
      float foam=sat((pos.z+(g+.023f)*3.43f+fine*.71f-2.12f)*1.62f);
      foam*=.62f+.38f*fine;
      if(c.haze>.013f)foam=sat((pos.z+.36f*g-.061f)*9.f);
      if(c.haze<.004f)foam*=.03f;
      float F=.045f+.855f*powf(1-sat(-dot(n,d)),4);
      V refract=albedo*(.5f+n.z*.65f+g*.81f);
      V reflect=sky(d-n*(2*dot(d,n)));
      V surf=mix(mix(refract,reflect,F),V{.68,.737,.76},foam*.84f);
      V air=sky(d);
      if (c.haze>.004f) air=mix(air,V{.31f,.398f,.455f},.68f);
      return mix(surf,air,1-expf(-c.haze*r.ray.tfar*1.72f));
    }
    if(m.type==2)albedo=albedo*(.677f+.327f*fine+.305f*noise(s*15,tv*13));
    if(m.type==3){
      float w=pos.z+.007f*noise(s*5,tv*4);
      albedo=albedo*(.41f+.79f*noise(s*2,w*152)+.375f*fine);
    }
    if(m.type==4){
      float q=noise(pos.x*2.4f,pos.y*2.4f);
      albedo=albedo*(.32f+.53f*noise(pos.x*71,pos.y*83)+.517f*fine+.31f*q);
      n=unit(n+V{(fine-.5f)*.53f,(noise(pos.x*141,pos.y*134)-.5f)*.47f,0});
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
    float haze=1-expf(-c.haze*max(.0f,r.ray.tfar-3.95f));
    if(m.type==4)result=result+sky(d)*(.142f*powf(1-sat(-dot(n,d)),3));
    V air=sky(d);
    if(c.haze>.004f)air=mix(air,V{.31f,.398f,.455f},.72f);
    return mix(result,air,haze);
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
 Camera c={vec(cam),vec(cam+3),vec(cam+6),vec(cam+9),unit(vec(cam+12)),vec(cam+15),vec(cam+18),vec(cam+21),cam[24],cam[25],cam[26],cam[27]};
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
    if(c.haze>=.004f){
      // Wind-driven rain, sampled in independent depth layers in angular coordinates.
      float drips=0;
      for(int j=0;j<4;j++){
         float nx=1024.f*(x-.32f*y)/w,ny=1024.f*y/w;
         float pitch=23.f+17.f*j;
         float a=nx/pitch+19.43f*j,b=(ny-(c.seconds*(1.18f+.28f*j)+j*.135f)*500)/pitch;
         float u=floorf(a),v=floorf(b),z=noise(u,v);
         float X=abs(a-u-.08f-.84f*noise(u+23,v-13))*pitch;
         float Y=abs((b-v-.5f)*pitch);
         drips+=sat(1.18f-X*1.4f)*sat((4.8f+2.9f*j-Y)*.76f)*z;
      }
      col=mix(col,V{.63f,.72f,.794f},min(.118f,drips*.138f));
    }
    out[3*index]=channel(col.x);out[3*index+1]=channel(col.y);out[3*index+2]=channel(col.z);
 }
 int err=int(rtcGetDeviceError(dev));
 rtcReleaseScene(scene);rtcReleaseDevice(dev);return err;
}
