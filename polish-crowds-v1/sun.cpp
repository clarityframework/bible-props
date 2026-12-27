// All coordinates entering the ray tracer are in metres, Z up.
#include "light.hpp"
#include <array>
#include <stdexcept>
inline void operator+=(V&a,V b){a=a+b;}
struct Vertex{V p,n,c;};
struct Tri{int a,b,c,k;};
struct Sample{V p,n,c;float t;int k;bool reverse;};
struct Layer{V p,ambient,direct,rays;float water;};
struct Buffer{Vertex* v; Tri* f;};
constexpr float tau=2*pi;
struct Scene {
 RTCDevice dev;
 RTCScene rt;
 vector<Buffer> buf;
 int mode,w,h,samples,revision;
 V eye,sun;
 Air sky;
 vector<Layer> film;
 Scene(int id,int r):mode(id),revision(r),sky(id==2?4:3,.45f,1,nullptr){
    dev=rtcNewDevice("threads=4");rt=rtcNewScene(dev);
 }
 ~Scene(){rtcReleaseScene(rt);rtcReleaseDevice(dev);}
 void add(int n,Vertex*v,int m,Tri*f){
  RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,v,0,sizeof(Vertex),n);
  rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,f,0,sizeof(Tri),m);
  rtcCommitGeometry(g);
  rtcAttachGeometryByID(rt,g,buf.size());buf.push_back({v,f});rtcReleaseGeometry(g);
 }
 bool cast(V p,V d,Sample&out,float range=130)const{
  RTCRayHit ray{};ray.ray={p.x,p.y,p.z,.0004f,d.x,d.y,d.z,0,range,~0u,0,0};
  ray.hit.geomID=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(rt,&ray);
  if(ray.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;
  auto &b=buf[ray.hit.geomID];
  auto f=b.f[ray.hit.primID];
  auto &a=b.v[f.a],&u=b.v[f.b],&v=b.v[f.c];
  float j=ray.hit.u,k=ray.hit.v,i=1-j-k;
  V n=unit(a.n*i+u.n*j+v.n*k);
  bool rev=dot(n,d)>0;
  out={p+d*ray.ray.tfar,rev?-n:n,a.c*i+u.c*j+v.c*k,ray.ray.tfar,f.k,rev};
  return true;
 }
 bool clear(V p,V d,float range=70)const{
  RTCRay ray={p.x,p.y,p.z,.0012f,d.x,d.y,d.z,0,range,~0u,0,0};
  rtcOccluded1(rt,&ray);
  return ray.tfar>=0;
 }
 V skyColor(V d)const{
  float mu=sat(dot(d,sun));
  V col=sky.sky(d);
  float angle=atan2f(d.x,d.y);
  for(int i=0;i<4;i++){
   float top=.148f-.029f*i-.117f*fb(angle*3.2f,21+i*7.22f,6)+.036f*ridge(angle*18,33*i,5);
   if(d.z<top){
     float cl=fb(40*angle,d.z*47,4);
     col=mix(V{.81,.695,.477},V{.083,.128,.143},.335f+.145f*i)*(.82f+.25f*cl);
     break;
   }
  }
  if(mode==2)col=mix(V{.382,.378,.312},col,ramp(-.063f,.174f,d.z));
  return col+V{1,.762,.391}*(.124f*powf(mu,13)+.391f*powf(mu,80)+1.52f*powf(mu,692)+7.12f*ramp(.99994f,.99999f,mu));
 }
 // Same exponential integral as the low layer of the indoor scattering model.
 float bank(float z0,float z1,float dist,float H)const{
  z0=max(0.f,z0);z1=max(0.f,z1);
  return fabsf(z0-z1)>.0001f?(expf(-z0/H)-expf(-z1/H))*H*dist/(z1-z0):expf(-z1/H)*dist;
 }
 vector<V> oils;
 Layer shade(V d,int a,uint32_t seed)const{
  Sample m;
  bool night=mode==2;
  if(!cast(eye,d,m,160))return {eye+d*70,night?V{.029,.063,.127}*(1-.74f*d.z):skyColor(d),{},{},0};
  V p=m.p,c=m.c,n=m.n;
  V shift=p+n*.0017f;
  bool leaf=m.k==3,skin=m.k==8,cloth=m.k==10||m.k==12;
  float u=p.x+.771f*p.y, v=p.z+p.y*.713f;
  float fine=noise(171*u,160*v);
  if(m.k==0||m.k==1||m.k==6||m.k==2){
     float large=fb(.763f*u,v,5);
     float grain=fb(12.73f*u,14.11f*v,4);
     float stain=fb(2*p.x+p.z,2*p.y+p.z,3);
     n=unit(n+V{fine-.5f,grain-.47f,stain-.479f}*.39f);
     c=c*(.284f+.734f*large+.364f*grain+.399f*fine);
     if(m.k==0){
       c=c*V{.74,.60,.47};
       if(mode==0){
         c=mix(c,V{.115,.123,.031},ramp(.34f,.738f,stain)*.57f);
       }
     }
  }
  if(cloth)c=c*(.811f+.273f*fine+.138f*noise(u*53,71*v));
  if(m.k==9||m.k==8)c=c*(.887f+.213f*fine);
  V key=unit(sun+V{pick(seed+11)-.5f,pick(seed+33)-.5f,pick(seed+43)-.5f}*.031f);
  float nd=dot(n,key);
  float lit=clear(shift,key)?1:0;
  float occ=0;
  for(int i=0;i<2;i++){
    float a0=tau*pick(seed+17*i+743),q=2*pick(seed+i+871)-1;
    V r=unit(n+V{cosf(a0)*sqrtf(1-q*q),sinf(a0)*sqrtf(1-q*q),q});
    occ+=clear(shift,r,i?2.6f:.47f)?.5f:0;
  }
  V skyc=night?V{.084,.157,.258}:V{.551,.66,.798};
  V lower=night?V{.047,.039,.035}:V{.214,.157,.104};
  float up=.51f+.417f*n.z;
  float contact=.164f+.836f*occ;
  V ambient=c*(mix(lower,skyc,up)*contact);
  float hk=sat(dot(n,unit(key-d)));
  float rough=leaf?.048f:skin?.024f:cloth?.016f:.013f;
  V scatter=leaf?V{.741,.93,.265}*sat(-nd):skin?V{.135,.037,.006}*sat(-nd):V{};
  V direct=(c*(W*sat(nd)+scatter)+W*(rough*powf(hk,22.f)))*lit;
  if(cloth)direct+=V{.13,.115,.084}*(sq(1-sat(-dot(n,d)))*lit);
  V local{};float phase=0,brightest=0;
  if(night){
    for(int i=0;i<(int)oils.size();i++){
      V b=oils[i]-p;
      float dist=len(b);
      if(dist>4.8f)continue;
      V dir=b/max(.001f,dist);
      float weight=1.f/(.068f+dist*dist);
      float open=clear(shift,dir,dist-.046f)?1:0;
      float wrap=sat((dot(n,dir)+.185f)*.891f);
      V diff=c*(.059f*contact+open*wrap);
      float spec=open*powf(sat(dot(n,unit(dir-d))),15)*rough;
      local+=(diff+W*spec)*weight;
      if(weight*(open+.04f)>brightest){brightest=weight*(open+.04f);phase=i*3.51f;}
    }
    if(m.k==5)local=V{13,8,6};
  }
  float fog=1-expf(-m.t*(night?.0153f:mode==0?.0081f:.0051f));
  float haze=powf(sat(dot(d,sun)),9.f);
  V tint=night?V{.032,.047,.092}:mix(V{.433,.511,.574},V{.881,.643,.374},haze);
  V shafts{};
  if(!night && haze>.035f){
    float u0=min(m.t,13.f);
    V q=eye+d*(u0*(a+pick(seed+91))/samples);
    if(clear(q,sun))shafts=V{1,.84,.63}*(haze*.009f*u0);
  }
  return {p,mix(ambient,tint,fog),(direct+shafts)*(1-fog),local,phase};
 }
 void setup(int width,int aa,float* opt){
  rtcCommitScene(rt);w=width;h=w*9/16;samples=aa;film.resize(w*h);
  Lens cam(opt);
  eye=cam.eye;
  sun=unit({opt[7],opt[8],opt[9]});sky.sun=sun;
  #pragma omp parallel for schedule(dynamic,3)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){
   int k=y*w+x;
   Layer sum{};
   int side=int(sqrtf(aa));
   for(int i=0;i<aa;i++){
    auto seed=scramble(k*815377u+i*97223u);
    float dx=(i%side+.28f+.44f*pick(seed+814))/side;
    float dy=(i/side+.28f+.44f*pick(seed+728))/side;
    Layer q=shade(cam.ray((x+dx-w*.5f)*36/w,(h*.5f-y-dy)*36/w),i,seed);
    sum.p+=q.p;sum.ambient+=q.ambient;sum.direct+=q.direct;sum.rays+=q.rays;sum.water+=q.water;
   }
   film[k]={sum.p/aa,sum.ambient/aa,sum.direct/aa,sum.rays/aa,sum.water/aa};
  }
 }
 void show(float* input,unsigned char*out){
  V key={input[0],input[1],input[2]};
  float t=input[3];
  #pragma omp parallel for schedule(static)
  for(int i=0;i<w*h;i++){
   auto &s=film[i];
   V c=s.ambient+s.direct*key;
   if(mode==2){
      float phi=s.water;
      float flux=1+.083f*sinf(3.48f*t+phi)+.037f*sinf(6.44f*t+1.93f*phi)+.044f*sinf(t+phi*.27f);
      c+=s.rays*V{.818f,.313f,.073f}*flux;
   }
   float r=1-.31f*(sq(float(i%w)/w-.5f)+sq(float(i/w)/h-.5f));
   c=c*(r*(mode==0?.653f:mode==1?.633f:.702f));
   int j=3*i;for(float q:{c.x,c.y,c.z}){
    float a=(q*(2.51f*q+.03f))/(q*(2.43f*q+.59f)+.14f);
    out[j++]=uint8_t(255*sqrtf(sat(a))+.5f);
   }
  }
 }
};
extern "C" void lamps(Scene*s,int count,V* v){s->oils.assign(v,v+count);}
extern "C" Scene* begin_view(int id,int r){return new Scene(id,r);}
extern "C" void add_part(Scene*s,int n,Vertex*v,int m,Tri*f){s->add(n,v,m,f);}
extern "C" void bake(Scene*s,int w,int aa,float*params){s->setup(w,aa,params);}
extern "C" void draw(Scene*s,float*params,unsigned char*b){s->show(params,b);}
extern "C" void finish(Scene*s){delete s;}
