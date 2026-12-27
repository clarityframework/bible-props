// Deterministic daylight and point-source study of the exported glTF geometry.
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
struct Texture{
 int n; unsigned char *p;
 V pixel(int x,int y){
   int i=3*((x%n)+(y%n)*n);return V{float(p[i]),float(p[i+1]),float(p[i+2])}/255.f;
 }
 V get(float u,float v){
   float x=fract(u)*n+n-.5f,y=fract(v)*n+n-.5f;
   return mix(mix(pixel(x,y),pixel(x+1,y),fract(x)),mix(pixel(x,y+1),pixel(x+1,y+1),fract(x)),fract(y));
 }
} maps[8];
struct Vert{V p,n;float u,v; V c;V t;float s;};
struct Tri{int i,j,k;};
struct Shape{Vert* v;Tri* f;int kind;};
RTCDevice device;
RTCScene scene;
vector<Shape> objects;
extern "C" void start(){
 if(!device)device=rtcNewDevice("threads=4");
 if(scene)rtcReleaseScene(scene);
 scene=rtcNewScene(device);objects.clear();
}
extern "C" void texture(int index,int n,unsigned char* p){maps[index]={n,p};}
extern "C" void geometry(int nv,int nf,int kind,Vert *v,Tri *f){
 auto g=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
 rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,v,0,sizeof(Vert),nv);
 rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,f,0,sizeof(Tri),nf);
 rtcCommitGeometry(g);rtcAttachGeometry(scene,g);rtcReleaseGeometry(g);
 objects.push_back({v,f,kind});
}
extern "C" void commit(){rtcCommitScene(scene);}
bool clearpath(V p,V d,float t=350){
 RTCRay ray={p.x,p.y,p.z,.00086f,d.x,d.y,d.z,0,t,~0U,0,0};
 rtcOccluded1(scene,&ray);return ray.tfar>=0;
}
extern "C" int clear(int n,V* p,float h){int count=0;for(int i=0;i<n;i++)if(!clearpath(p[i],{0,0,1},h))++count;return count;}
struct Sample{V p,n,c,d;float dist,ao,sky;int k;};
void material(Sample &s,int k,float u,float v,V n,V T,V c,float sign){
 float facing=dot(n,s.d);
 if(k<4){
    V a=maps[k*2].get(u,v);
    if(k==2){
        float scale=sat((s.dist-2.f)/33.f);
        a=mix(a,V{.6235f,.4863f,.3412f},.315f+.66f*scale);
    }
    c=c*a*a;
    V b=maps[k*2+1].get(u,v)*2.f-WHITE;
    if(k==3)b=mix(V{0,0,1},b,.23f); if(k==0)b=mix(V{0,0,1},b,.481f); if(k==2)b=mix(V{0,0,1},b,.43f/(1.f+s.dist*.11f));
    V B=unit(cross(n,T));T=cross(B,n);
    n=unit(n*b.z+T*b.x+B*(sign*b.y));
 }
 if(k==8){
   V p=s.p;
   float i=p.z*4.67f+.23f*p.y;
   n=unit(n+V{.006f*cosf(7*i),.013f*sinf(p.x*5-p.y*4+p.z),.014f*sinf(i*.41f+5*p.x)});
 }
 if(facing>0)n=n*(-1);
 s.n=n;s.c=c;s.k=k;
}
unsigned hash32(unsigned x){
 x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;
}
float rnd(int i){return (hash32(i)&0xffffff)/16777216.f;}
const float PI=3.14159265f;
Sample trace(V o,V d,int seed,int quality,bool indoor){
 Sample s={};s.d=d;
 RTCRayHit ray={};ray.ray={o.x,o.y,o.z,.001f,d.x,d.y,d.z,0,4900,~0U,0,0};
 ray.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(scene,&ray);
 if(ray.hit.geomID==RTC_INVALID_GEOMETRY_ID){s.k=-1;s.dist=4900;return s;}
 Shape h=objects[ray.hit.geomID];Tri f=h.f[ray.hit.primID];
 Vert a=h.v[f.i],b=h.v[f.j],c=h.v[f.k];
 float u=ray.hit.u,v=ray.hit.v,w=1-u-v;
 s.dist=ray.ray.tfar;
 s.p=o+d*s.dist;
 V n=unit(a.n*w+b.n*u+c.n*v);
 material(s,h.kind,a.u*w+b.u*u+c.u*v,a.v*w+b.v*u+c.v*v,n,
            a.t*w+b.t*u+c.t*v,a.c*w+b.c*u+c.c*v,a.s);
 if(dot(n,d)>0)n=n*(-1);
 V A=unit(cross(n,abs(n.z)<.8f?V{0,0,1}:V{1,0,0})),B=cross(n,A);
 int count=quality;
 if(s.dist>95&&count>0)count=max(2,count/3);
 float ao=0,sky=0;
 float phase=rnd(seed);
 for(int i=0;i<count;i++){
   float k=(i+.5f)/count,t=(phase+i*.61803398875f)*2*PI;
   V l=n*sqrtf(1-k)+(A*cosf(t)+B*sinf(t))*sqrtf(k);
   if(clearpath(s.p,l,indoor?.43f:1.48f)){
     ao+=1;
     if(l.z>0 && !indoor && clearpath(s.p,l,16))sky+=l.z;
   }
 }
 s.ao=count?ao/count:1;s.sky=count?sky/count:.41f;
 return s;
}
struct View{V origin,at;float fov;};
vector<Sample> buf;
V eye;
int W,H,AA;
extern "C" void prepare(int width,int height,int quality,int samples,int interior,View* view){
 W=width;H=height;AA=samples;buf.resize(W*H*AA);
 eye=view->origin;
 V L=unit(view->at-eye),R=unit(cross(L,V{0,0,1})),U=cross(R,L);
 float scale=2*tanf(view->fov*PI/360.f)/W;
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++)for(int k=0;k<AA;k++){
   int id=(i+j*W)*AA+k;
   float a=(k+.5f)/AA,b=fract(k*.61803399f+.5f*(1-(AA-1)*.61803399f));
   V d=unit(L+R*((i+a-W*.5f)*scale)+U*((H*.5f-j-b)*scale));
   buf[id]=trace(eye,d,id,quality,interior);
 }
}
struct Light{V sun,solar,ambient,zenith,horizon;float exposure,haze,mode,cy,opening,soft;};
V air(V d,Light& l){
 float h=sat(d.z),up=1-expf(-5.9f*h);
 float sep=length(d-l.sun);
 float facing=sat((dot(d,l.sun)+.75f)*.593f);
 V a=mix(l.horizon*(.29f+.71f*sq(facing)),l.zenith,up);
 float f=.57f*sinf(29*d.z+2.4f*d.y)+.31f*sinf(58*d.z+7.3f*d.y+.7f*cosf(d.x*9+d.z*19))+.11f*sinf(241*d.z+42*d.y)+.065f*cosf(447*d.z+27*d.x-31*d.y);
 a=mix(a,l.horizon,sat((f-.32f)*1.84f)*.224f*up);
 float disk=sat((.013f-sep)*1210);
 float sun=1/(1+95.f*sq(sep));
 return a+l.solar*(.123f*sun+.32f*sq(sun)+disk*4.f);
}

vector<V> lantern;
bool room=false;
extern "C" void gallery(int q){room=q;}
extern "C" void lamps(int n,V* p){lantern.assign(p,p+n);}
V shade(Sample s,Light &l,int ns){
 V n=s.n,c=s.c,p=s.p;
 if(s.k<0)return air(s.d,l);
 bool inside=false;
 V d=unit(l.sun);
 float nd=sat(dot(n,d)),sh=0;
 if(nd>0)for(int i=0;i<ns;i++){
   float t=i*2.39996f,k=l.soft*sqrtf((i+.4f)/ns);
   V ray=unit(d+V{cosf(t)*k,sinf(t)*k,.79f*k*cosf(t)});
   if(clearpath(p+n*.0016f,ray,2650))sh+=1.f/ns;
 }
 float noise=rnd(int(227*p.x+31*p.z)+int(311*p.y+151*p.z)*591);
 float ao=s.ao,a=.195f+.52f*ao+.45f*s.sky;
 if(s.k==4||s.k==0||s.k==1){
   float grit=.88f+.15f*noise+.084f*sinf(24*p.x+17*p.y+44*p.z)*sinf(29*p.x+27*p.y-13*p.z);
   c=c*(grit+.095f);
 }
 if(s.k==9||s.k==10)a*=.733f+.432f*noise;
 V col=c*(l.ambient*((.65f+.41f*sat(n.z))*a)+V{.18f,.12f,.076f}*(ao*(1-n.z)*l.ambient.x));
 col=col+c*l.solar*(sh*nd*.805f);
 if(room){
   float edge=1.f/(.62f+.62f*sq(p.x)+.93f*sq(p.y)+.6f*sq(p.z-.8f));
   col=col+c*V{.402f,.294f,.189f}*(edge*(.49f+.61f*ao)*(.34f+sat(n.x)));
 }
 if(s.k==6){
   return mix(V{5.9f,1.63f,.247f}*c*(1.28f+.42f*noise),l.horizon,1-expf(-l.haze*s.dist));
 }
 for(V w:lantern){
   V to=w-p;
   float r=length(to);
   if(r<3.f){
     V ray=unit(to);
     float m=(r<.17f||clearpath(p+n*.001f,ray,r-.14f))?1.f:.12f;
     col=col+c*V{1.83f,.364f,.064f}*(.011f*(.18f+m*sat(dot(n,ray)))/(.006f+r*r));
   }
 }
 if(s.k==15){
   V refl=unit(s.d-n*(2*dot(s.d,n)));
   Sample q=trace(p+n*.002f,refl,5,0,inside);
   V sky=air(refl,l);
   float spec=powf(sat(dot(refl,d)),182.f);
   V env=(q.k<0||q.k==15)?sky:mix(q.c*(l.ambient+l.solar*(.76f*sat(dot(q.n,d)))),sky,sat(q.dist*.00077f));
   float f=.137f+.72f*powf(1.f-sat(-dot(n,s.d)),3.f);
   col=mix(col,env,f)+l.solar*(spec*2.71f*sh);
 }

 if(s.k==8){
   V out=unit(s.d-n*(2*dot(s.d,n)));
   Sample q=trace(p+n*.0018f,out,1,0,inside);
   V mirror;
   if(q.k<0)mirror=air(out,l)*1.25f;
   else{
     float occ=clearpath(q.p+q.n*.002f,d,1040)?1:.16f;
     mirror=q.c*(l.ambient*.75f+l.solar*(sat(dot(q.n,d))*occ*.71f));
     if(inside)mirror=mirror+q.c*V{.361f,.391f,.394f};
     if(q.k==6)mirror=V{4,1.2f,.31f};
     if(inside&&s.k==11)mirror=mirror*.57f;
   }
   float spec=powf(sat(dot(out,d)),87)*12+powf(sat(dot(out,d)),14)*1.54f;
   col=col*.214f+c*(mirror*(s.k==8?1.17f:.8f)+l.solar*(spec*sh));
   if(inside)col=col+c*V{.633f,.525f,.349f}*powf(sat(dot(out,unit(V{.89f,-.398f,.07f}))),9);
 }
 if(s.k==11){
   float sparkle=powf(sat(dot(n,unit(l.sun-s.d))),34);
   float rim=powf(1-sat(-dot(n,s.d)),1.94f);col=V{.033f,.064f,.082f}+V{.87f,.912f,.995f}*(sparkle*3.6f+.162f*rim+.24f*sq(sat(-n.z))+3.1f*powf(sat(dot(n,unit(V{.41f,.3f,.84f}-s.d))),123.f));
 }
 if(s.k==5)col=col+c*l.solar*(.45f*sq(sat(dot(s.d,d)))*ao);
 float mist=sat((1.49f-p.z)*.86f);
 float thick=l.mode==5?1+mist*(1.69f+.45f*sinf(1.2f*p.y+.9f*p.z)+.32f*cosf(.62f*p.x)):1;
 float haze=1-expf(-l.haze*max(0.f,s.dist-l.opening)*thick);
 return mix(col,mix(l.zenith,l.horizon,.47f+.38f*sat(dot(d,s.d)))*.663f,haze);
}
V atmosphere(Sample s,Light &l,V c){
 if(!room)return c;
 // Length of view ray inside the sunlit part of the chamber.
 // Intersect the projection of the front and back jambs.
 float t0=0.f,t1=s.dist;
 V u=l.sun/l.sun.x;
 auto bound=[&](float a,float v,float lo,float hi){
    if(abs(v)<1.e-6){if(a<lo||a>hi)t1=-1;return;}
    float x=(lo-a)/v,y=(hi-a)/v;
    t0=max(t0,min(x,y));t1=min(t1,max(x,y));
 };
 bound(eye.x,s.d.x,-3.23f,-.52f);
 for(float x:{-.52f,0.f}){
    V a=eye+(u*(x-eye.x)),b=s.d-u*s.d.x;
    bound(a.y,b.y,-.315f,.315f);bound(a.z,b.z,0.f,1.30f);
 }
 float t=max(0.f,t1-t0);
 return c+l.solar*(.024f*t*(.34f+sq(sat(dot(u,s.d)))));
}
float tone(float x){
 x=max(0.f,x);
 return sat((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f));
}
extern "C" void render(Light *l,int shadows,unsigned char *res){
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  V col={};int id=j*W+i;
  for(int k=0;k<AA;k++)col=col+atmosphere(buf[id*AA+k],*l,shade(buf[id*AA+k],*l,shadows));
  col=col*(l->exposure/AA);
  for(int m=0;m<3;m++)
    res[3*id+m]=(uint8_t)(.5f+255*powf(tone((&col.x)[m]),1/2.2f));
 }
}

extern "C" void distances(int n,V *p,V *d,float *out){
 for(int i=0;i<n;i++){
  RTCRayHit r={};r.ray={p[i].x,p[i].y,p[i].z,.0001f,d[i].x,d[i].y,d[i].z,0,4900,~0U,0,0};
  r.hit.geomID=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(scene,&r);
  out[i]=r.ray.tfar;
 }
}
