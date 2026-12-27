// All coordinates entering the ray tracer are in metres, Z up.
#include "light.hpp"
#include <array>
#include <stdexcept>
inline void operator+=(V&a,V b){a=a+b;}
struct Vertex{V p,n,c;};
struct Tri{int a,b,c,k;};
struct Sample{V p,n,c;float t;int k;bool reverse;};
struct Layer{V p,ambient,direct,rays;float phase;};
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
  if(mode==1){
    float x=angle;
    col=mix(V{1.17f,.923f,.614f},V{.365,.573,.814},ramp(-.057f,.147f,d.z));
    for(int i=0;i<4;i++){
      float u0=x*6.7f+3.1f*i;
      float height=.038f-.038f*i+fb(u0,.26f*i+2.19f,6)*.074f;
      float terrace=fb(u0*9,d.z*21,4);
      float brush=fb(x*268,d.z*158,3);
      if(d.z<height+.008f*brush){
        V tint=mix(V{.648,.594,.477},V{.103,.088,.048},i*.297f);
        col=tint*(.623f+.662f*terrace+.36f*brush);
        col=mix(col,V{.669,.69,.684},.661f-.167f*i);
      }
    }
  }else{
    float height=-.124f+.114f*fb(4.5f*angle,3.2f,5);
    col=mix(V{.649,.694,.73},V{.81,.675,.462},ramp(-.17f,.02f,d.z));
    for(int i=0;i<3;i++){
      float line=height+.045f*fb(11*angle+19*i,18,4)-.029f*i;
      if(d.z<line){
        float dust=fb(58*angle,d.z*124,5);
        V haze=mix(V{.464,.479,.46},V{.202,.176,.119},.376f*i);
        col=haze*(.711f+.564f*dust);
      }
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
  if(revision>=3){
    float localHeight=max(0.f,p.z);
    if(m.k==1||m.k==6||m.k==0){
      // On limestone the sheltered lower courses carry a graphite grey tide mark.
      float run=fb(2.36f*p.x+1.97f*p.y,.531f*p.z,5);
      float breakage=fb(.53f*u+run,.93f*v,4);
      float crumb=fb(35*u,35*v,3);
      float patches=ramp(.518f,.706f,.64f*run+.36f*breakage+.325f*(crumb-.44f));
      float crust=ramp(.614f,.81f,crumb+.14f*fine);
      if(m.k==0){
        float grass=sat(.77f*patches+.23f*crust);
        c=c*(.54f+.546f*breakage+.424f*crumb+.343f*sat(8*(fine-.86f)));
        if(mode==0){
           float visit=1-ramp(2.9,7.7,abs(p.x)+2*run);
           float trail=powf(visit,2.f)*(.72f+.28f*breakage);
           float brush=fb(.42f*p.x+1.31f*breakage,.68f*p.y+run,5);
           float scruff=ramp(.327f,.655f,brush+.296f*grass)*(1-.724f*trail);
           c=mix(c,V{.075f,.079f,.025f}*(.21f+1.31f*crumb),.89f*scruff);
           c=c*(.847f+.294f*trail);
        }else c=c*V{.773f,.689f,.677f};
      }else{
        float wet=1-ramp(.11f,.94f+1.34f*run,localHeight+.36f*breakage-.37f);
        c=c*mix(V{.971,.939,.889},V{.451,.427,.391},sat(.51f*patches+.34f*crust+wet*(.837f-.42f*abs(n.z))));
        if(mode==1 && abs(n.z)>.77f){
           float dust=ramp(1.31f,3.1f,abs(p.x)+.744f*run+patches*.423f);
           c=mix(c,V{.319,.226,.142}*(.26f+1.17f*crumb),dust*.79f);
           c=c*(.891f+.271f*breakage);
        }
        n=unit(n+V{run-.49f,crumb-.47f,breakage-.515f}*(.45f+.36f*crust));
      }
    }
    if(cloth){
      float seam=fb(u*7.3f,v*8.4f,3);
      float thread=sinf(617*u+1.43f*sinf(20*v))*cosf(574*v);
      c=c*(.773f+.407f*seam+.151f*thread);
      n=unit(n+V{seam-.551f,fine-.483f,thread}*.086f);
      if(mode!=0 && localHeight<.39f)c=mix(c,V{.118f,.079f,.044f},.37f*(1-ramp(0,.39f,localHeight)));
    }
    if(m.k==2)c=c*(.41f+.943f*fb(14*p.x+14*p.y,2.8f*p.z,5));
    if(m.k==4)c=mix(c,V{.59f,.328f,.136f},.69f*ramp(.56f,.85f,fine));
    if(leaf){
      float vein=fb(u*14,18*v,4);
      n=unit(n+V{vein-.48f,noise(u*35,v*43)-.5f,noise(v*9,u*16)-.5f}*1.37f);
      c=c*(.275f+1.352f*vein+.116f*fine);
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
  V skyc=night?V{.103,.161,.281}:V{.442,.539,.683};
  V lower=night?V{.041,.032,.032}:V{.217,.149,.097};
  float up=.51f+.417f*n.z;
  float contact=.164f+.836f*occ;
  V ambient=c*(mix(lower,skyc,up)*contact);
  float hk=sat(dot(n,unit(key-d)));
  float rough=leaf?.048f:skin?.024f:cloth?.016f:.013f;
  V scatter=leaf?V{.741,.93,.265}*sat(-nd):skin?V{.135,.037,.006}*sat(-nd):V{};
  V direct=(c*(W*sat(nd)+scatter)+W*(rough*powf(hk,22.f)))*lit;
  if(cloth)direct+=V{.13,.115,.084}*(sq(1-sat(-dot(n,d)))*lit);
  if(revision>=3){
    // Overhead light meets foreground shade and a warm, irregular bounce.
    float grazing=1.f-sat(-dot(n,d));
    if(!night){
      float lane=fb(.232f*p.x+.357f*p.y+.24f*p.z,.37f*p.y,4);
      V fill=V{.38,.275,.156}*((.32f+.68f*lane)*contact);
      ambient+=c*fill*(.44f+.56f*sat(-n.z));
      if(mode==0){
        float shadow=ramp(-11.7,-8.41,p.y+lane*2.19f-1.174f+.51f*p.z);
        direct=direct*(.235f+.765f*shadow);
        ambient=ambient*(.69f+.31f*shadow);
      }
      if(mode==1){
        direct=direct*(.73f+.413f*lane);
        if(skin || cloth || m.k==9)ambient+=V{.084,.104,.146}*(grazing*grazing*contact);
      }
    }
  }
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
    if(m.k==5)local=V{19,12,8};
    if(revision>=3){
      if(skin||cloth||m.k==9)
        direct+=V{.069f,.081f,.102f}*(sq(1-sat(-dot(n,d)))*lit);
      // Single scattering near an unobstructed flame integrated along the eye ray.
      for(auto source:oils){
         V to=source-eye;
         float distance=dot(to,d);
         if(distance<0 || distance>m.t+.049f)continue;
         float r2=dot(to-d*distance,to-d*distance);
         if(r2<.58f && clear(eye,unit(to),len(to)-.057f))
            local+=V{1,.822f,.43f}*(.061f*expf(-12.f*r2)+.411f*expf(-196.f*r2));
      }
    }
  }
  float fog=1-expf(-m.t*(night?.0173f:mode==0?.0067f:.0064f));
  float haze=powf(sat(dot(d,sun)),9.f);
  V tint=night?V{.058,.072,.124}:mix(V{.433,.511,.574},V{.881,.643,.374},haze);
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
    sum.p+=q.p;sum.ambient+=q.ambient;sum.direct+=q.direct;sum.rays+=q.rays;sum.phase+=q.phase;
   }
   film[k]={sum.p/aa,sum.ambient/aa,sum.direct/aa,sum.rays/aa,sum.phase/aa};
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
      float phi=s.phase;
      float flux=1+.083f*sinf(3.48f*t+phi)+.037f*sinf(6.44f*t+1.93f*phi)+.044f*sinf(t+phi*.27f);
      c+=s.rays*V{.901f,.358f,.108f}*flux;
   }
   float r=1-.746f*(sq(float(i%w)/w-.5f)+sq(float(i/w)/h-.5f));
   c=c*(r*(mode==0?.639f:mode==1?.737f:.821f));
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
