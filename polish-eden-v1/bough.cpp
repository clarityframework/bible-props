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
 Layer shade(V d,int a,uint32_t seed)const{
  Sample m;
  if(!cast(eye,d,m))return {eye+d*70,skyColor(d),{},{},0};
  V c=m.c,p=m.p,n=m.n;
  bool leaf=m.k==1||m.k==2||m.k==5||m.k==6;
  V shift=p+n*.00045f;
  float angle=pick(seed)*tau,r=.006f*sqrtf(pick(seed+39));
  V key=unit(sun+V{r*cosf(angle),r*sinf(angle),.007f*(pick(seed+314)-.5f)});
  float lit=clear(shift,key)?1:0;
  V ambient{},direct{};
  V skylight=mode==0?V{.38,.534,.693}:V{.507,.679,.811};
  float spec=0;
  if(m.k==10){
   float u=fb(p.x*1.11f,p.y*3.725f,4);
   float v=fb(p.x*6.28f+u,p.y*20.59f+1.41f*u,4);
   n=unit({(u-.508f)*.217f+.063f*(v-.5f),.155f*(v-.48f)+.033f*sinf(p.y*8.1f+p.x*2+12*u),1});
   V ray=unit(d-n*(2*dot(n,d)));ray.z=abs(ray.z);
   Sample h;
   V refl=cast(p,ray,h,75)?h.c*(skylight*.396f+W*(.58f*sat(dot(h.n,sun))*clear(h.p,sun))):skyColor(ray);
   float t=cast(p,-Z,h,2)?h.t:2;
   V tint=mix(V{.117,.157,.104},V{.028,.192,.213},ramp(0,.53,t))*(.82f+.373f*u);
   float f=(.089f+.082f*ramp(.08f,.44f,t))+.786f*powf(1-sat(-dot(n,d)),3.25f);
   ambient=mix(tint*.492f,refl,f);
   if(mode==0)ambient=ambient+V{.661,.297,.112}*(.53f*ramp(-6,11,p.y)*(.367f+.76f*u));
   direct=tint*((1-f)*.418f*lit);
   spec=lit*powf(sat(dot(ray,sun)),348)*.517f;
  }else{
   if(m.k==9 || m.k==8 || m.k==0){
    float x=p.x,y=p.y,z=p.z;
    float grain=fb(21*x+13*z,23*y+36*z,3),fleck=noise(193*x+207*z,y*211);
    float broad=fb(2.13f*x+z,1.37f*y-1.14f*z);
    if(m.k==9 && mode!=2){
      float rim=ramp(-.032f,.154f,z+.052f*(grain-.5f));
      c=mix(V{.225,.177,.114},c,rim);
      c=c*(.713f+.498f*ridge(9*x,8*y,5));
    }
    if(m.k==9 && mode==2){
      float edge=fabsf(x+.35f*sinf(.85f*y)+.74f*(broad-.5f));
      float verge=ramp(.81f,2.55f,edge+grain*.67f);
      c=mix(V{.465,.328,.175},V{.117,.138,.045},verge)*(.511f+.541f*broad);
    }
    if(m.k==0){
      float cut=ridge((x+1.243f*y)*36+fb(x*5,y*4)*6,z*4.717f,4);
      c=c*(.32f+.86f*cut);
      float plait=fb(16*x+7.6f*y+1.983f*broad,z*.984f,5);
      float fissure=ramp(.42f,.61f,plait);
      n=unit(n+V{fissure-.38f,.44f-fissure,0}*.362f);
      c=c*(.67f+.624f*fissure);
    }
    c=c*(.34f+.511f*grain+.412f*fleck+.336f*broad);
    n=unit(n+V{grain-.5f,fleck-.5f,0}*.596f);
   }
   if(m.k==2&&m.reverse)c=c*V{1.08,1.13,1.22}+V{.208,.217,.207};
   float occ=0;
   for(int i=0;i<2;i++){
    float a0=tau*pick(seed+17*i+743),u=pick(seed+i+871);
    V q=unit(n+V{cosf(a0)*sqrtf(1-u*u),sinf(a0)*sqrtf(1-u*u),u});
    occ+=clear(shift,q,i?1.92f:.45f)?.5f:0;
   }
   float skyc=(.36f+.337f*n.z)*(.271f+.729f*occ);
   ambient=c*(skylight*skyc+V{.142,.104,.063}*((1-n.z)*(.271f+.82f*occ)));
   float nd=dot(n,key);
   V through=leaf?V{.755,.882,.296}*sat(-nd):V{};
   direct=c*(W*sat(nd)+through)*lit;
   spec=lit*powf(sat(dot(n,unit(key-d))),leaf?36:25)*(leaf?.043f:.012f);
   if(m.k==3)ambient=ambient+c*.471f;
   if(m.k==0 && mode==1)ambient=ambient+c*V{.102,.08,.047}*occ;
  }
  float forward=sat(dot(d,sun));
  float haze=1-expf(-m.t*(mode==0?.0027f:mode==1?.0101f:.0104f)-.026f*bank(eye.z,p.z,m.t,.44f));
  if(d.z>-.21f)haze=mix(haze,.98f,ramp(mode==2?15:18,mode==2?26:41,m.t));
  float phi=powf(forward,8);
  V fog=mix(V{.355,.423,.515},V{.915,.742,.447},phi);
  if(mode==2)fog=mix(fog,V{.382,.378,.312},ramp(16,23,m.t));
  if(mode==1 && m.t>19){
   haze=mix(haze,.71f,ramp(22,39,m.t));
   fog=mix(fog,V{.399,.449,.471},ramp(17,32,m.t)*.668f);
  }
  ambient=mix(ambient,fog,haze);direct=(direct+W*spec)*(1-haze);
  if(m.k==8||m.k==0){
   float lichen=fb(p.x*13+p.z*18,p.y*18,4);
   ambient=mix(ambient,ambient*V{1.05,1.35,.88},.784f*ramp(.49f,.711f,lichen));
  }
  float path=0;
  if(mode!=0&&forward>.4f){
   float span=min(17.f,m.t);
   for(int j=0;j<3;j++){
     float t=span*(j+(a+pick(seed+19*j+113))/samples)/3;
     if(clear(eye+d*t,sun))path+=expf(-.073f*t)*span/3;
   }
  }
  V shaft=V{1,.861,.653}*((mode==2?.0145f:.0086f)*path*phi);
  return {p,ambient,direct,shaft,m.k==10?1.f:0.f};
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
  float front=input[3],width=input[4],t=input[5];
  #pragma omp parallel for schedule(static)
  for(int i=0;i<w*h;i++){
   Layer s=film[i];V p=s.p;
   float edge=p.y*.76f+.47f*p.x+1.21f*p.z+.53f*sinf(.756f*p.x+.37f*p.y);
   float drift=.67f*noise(.29f*p.x+.17f*t,.34f*p.y)+.33f*noise(p.x+2*p.z,p.y+.24f*t);
   edge+=(drift-.5f)*3.6f;
   float lit=ramp(front-width,front+width,edge);
   float power=mode==0?.571f+.429f*lit:mode==2?.674f+.326f*lit:1;
   float air=.89f+.18f*sinf(p.x*3.2f+p.y*1.7f-t*.34f)+.11f*sinf(p.y*3.72f-p.x*2.8f+t*.49f);
   V c=s.ambient+(s.direct+s.rays*(air+.11f))*key*power;
   if(mode==0 && s.water>0){
    float swell=fb(3.27f*p.x+.4f*sinf(.76f*p.y-t),7.73f*p.y+1.82f*t,3);
    float ripple=noise(9.78f*p.x+2.31f*swell,13.59f*p.y+.98f*t);
    float shine=ramp(.47f,.83f,.38f*ripple+.62f*swell);
    c=c*(1+s.water*.258f*(swell-.47f))+V{.104,.075,.043}*(s.water*shine*(.72f+lit));
   }
   if(mode==2){
    float fleck=fb(2.44f*p.x+1.33f*p.z+.153f*t,2.74f*p.y+.11f*t,3);
    float open=ramp(.33f,.59f,fleck);
    c=c+s.rays*key*((.2f+.48f*open)*power)-s.direct*key*((1-open)*.174f*power);
   }
   float r=1-.19f*(sq(float(i%w)/w-.5f)+sq(float(i/w)/h-.5f));
   c=c*(r*(mode==0?1.118f:mode==1?.726f:.779f));
   int j=3*i;for(float q:{c.x,c.y,c.z}){
    float a=(q*(2.51f*q+.03f))/(q*(2.43f*q+.59f)+.14f);
    out[j++]=uint8_t(255*sqrtf(sat(a))+.5f);
   }
  }
 }
};
extern "C" Scene* begin_view(int id,int r){return new Scene(id,r);}
extern "C" void add_part(Scene*s,int n,Vertex*v,int m,Tri*f){s->add(n,v,m,f);}
extern "C" void bake(Scene*s,int w,int aa,float*params){s->setup(w,aa,params);}
extern "C" void draw(Scene*s,float*params,unsigned char*b){s->show(params,b);}
extern "C" void finish(Scene*s){delete s;}
