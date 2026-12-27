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
struct Sample{V p,n,c,d;float dist,ao,sky;int k;};
void material(Sample &s,int k,float u,float v,V n,V T,V c,float sign){
 float facing=dot(n,s.d);
 if(k<4){
    V a=maps[k*2].get(u,v);
    c=c*a*a;
    V b=maps[k*2+1].get(u,v)*2.f-WHITE;
    V B=unit(cross(n,T));T=cross(B,n);
    n=unit(n*b.z+T*b.x+B*(sign*b.y));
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
 RTCRayHit ray={};ray.ray={o.x,o.y,o.z,.001f,d.x,d.y,d.z,0,500,~0U,0,0};
 ray.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(scene,&ray);
 if(ray.hit.geomID==RTC_INVALID_GEOMETRY_ID){s.k=-1;s.dist=500;return s;}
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
 if(s.k==5||s.dist>20)count=max(4,count/3);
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
 s.ao=ao/count;s.sky=sky/count;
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
 float mu=sat(dot(d,l.sun)),up=sqrtf(sat(d.z*1.63f));
 V a=mix(l.horizon,l.zenith,up);
 float g=1/(1+70*(1-mu));
 a=a+l.solar*(.38f*g+1.5f*sq(sq(g)));
 float x=d.x/(.01f+max(.01f,d.z)),y=d.y/(.01f+max(.01f,d.z));
 float filaments=.43f*sinf(1.7f*x+.7f*sinf(y*2.1f))+.29f*sinf(x*3+y*5.f)+.22f*sinf(x*6.71f-y*16)+.14f*cosf(x*15+y*25)+.06f*sinf(y*42+x*41);
 return mix(a,l.horizon,sat(filaments*1.21f-.26f)*.26f*up);
}
bool wheel(Sample &s,float cy){
 if(s.d.x<=0)return false;
 float t=(.0005f-eye.x)/s.d.x;
 if(t<0||t>s.dist)return false;
 V p=eye+s.d*t;float y=p.y-cy,z=p.z-.65f;
 bool edge=y*y+z*z>.75f*.75f;
 if(edge){
   float a=sq(s.d.y)+sq(s.d.z),b=y*s.d.y+z*s.d.z,det=b*b-a*(y*y+z*z-.5625f);
   if(det<=0||b>0)return false;
   float dt=(-b-sqrtf(det))/a;
   if(dt*s.d.x>.30f||t+dt>s.dist)return false;
   t+=dt;p=eye+s.d*t;y=p.y-cy;z=p.z-.65f;
 }
 s.p=p;s.dist=t;s.ao=.57;s.sky=0;
 float theta=-(cy+1.36f)/.75f,C=cosf(theta),S=sinf(theta);
 V T=edge?V{1,0,0}:V{0,C,S},N=edge?unit(V{0,y,z}):V{-1,0,0};
 float u=edge?p.x:C*y+S*z,v=edge?atan2f(z,y)*.75f-.75f*theta:C*z-S*y;
 material(s,0,u/1.7f+.3f,v/1.7f+.3f,N,T,WHITE*.79f,-1);
 return true;
}
float through(V p,V d,float cy){
 if(d.x<.2f)return 0;
 V q=p+d*((.0005f-p.x)/d.x);
 V r=p+d*((-.52f-p.x)/d.x);
 if(p.x<-.52f&&(abs(r.y)>.315f||r.z>1.3f||r.z<0))return 0;
 if(abs(q.y)>.315f||q.z<0||q.z>1.3f)return 0;
 return sat((sqrtf(sq(q.y-cy)+sq(q.z-.65f))-.747f)*180);
}
V shade(Sample s,Light &l,int ns){
 bool interior=l.mode>=1&&l.mode<5;
 bool disk=interior&&l.mode!=4&&wheel(s,l.cy);
 if(s.k<0)return air(s.d,l);
 V x=s.p,n=s.n,c=s.c;
 float ao=s.ao;
 if(s.k==6)return V{7,2.8,.52};
 if(interior && (x.x<.0006f||disk)){
   if(l.mode==2){
     V delta=V{-2.64f,.171f,.468f}-x;
     float dist=length(delta);
     float nl=max(0.f,dot(n,delta/dist));
     float vis=clearpath(x,delta/dist,dist-.024f);
     return c*V{1,.52f,.204f}*((.021f+.104f*ao+.57f*nl*vis)/(.08f+sq(dist))+.043f*ao);
   }
   V win=V{0,.04,.76}-x;
   float a=.16f+.84f*max(dot(n,unit(win)),0.f);
   float ambient=(.063f+.937f*ao)*(.0054f+.011f*ao+l.opening*(.142f+1.55f*a/(.78f+dot(win,win))));
   if(disk)ambient*=.23f;
   V col=c*l.ambient*ambient;
   if(!disk&&l.mode!=3&&x.x<-.002f){
      float NL=max(0.f,dot(n,l.sun));
      if(NL>0&&through(x,l.sun,l.cy)>0&&clearpath(x,l.sun,80)){
         col=col+c*l.solar*(.71f*NL*through(x,l.sun,l.cy));
      }
   }
   return col;
 }
 float nd=dot(n,l.sun);
 if(s.k==5)nd=max(nd,-nd*.37f);
 float sh=0;
 if(nd>0)for(int i=0;i<ns;i++){
   float t=i*2.39996f,k=l.soft*sqrtf((i+.4f)/ns);
   V d=unit(l.sun+V{cosf(t)*k,sinf(t)*k,.52f*k*sinf(2*t)});
   if(clearpath(x,d))sh+=1.f/ns;
 }
 float height=sat(.52f+.48f*n.z);
 float a=.074f+.56f*ao+.574f*s.sky;
 V col=c*(l.ambient*((.42f+.68f*height)*a)+V{.15f,.1f,.056f}*(ao*(1-height)*l.ambient.x));
 col=col+c*l.solar*(sh*max(0.f,nd)*(l.mode==5?.66f:.74f));
 if(s.k==5)col=col+V{.02f,.023f,.012f}*(sh*max(0.f,nd)*(l.mode==5?.66f:.74f));
 if(!interior&&l.mode==0&&x.x<-.02f&&abs(x.y)<1.91f&&x.z<1.77f)col=col*(.014f+.38f*expf(4*x.x));
 float haze=1-expf(-l.haze*max(0.f,s.dist-9.5f));
 return mix(col,l.horizon,haze);
}
float tone(float x){
 x=max(0.f,x);
 return sat((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f));
}
extern "C" void render(Light *l,int shadows,unsigned char *res){
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  V col={};int id=j*W+i;
  for(int k=0;k<AA;k++)col=col+shade(buf[id*AA+k],*l,shadows);
  col=col*(l->exposure/AA);
  for(int m=0;m<3;m++)
    res[3*id+m]=(uint8_t)(.5f+255*powf(tone((&col.x)[m]),1/2.2f));
 }
}
