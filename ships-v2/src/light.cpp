// Deterministic daylight and point-source study of the exported glTF geometry.
#include <embree4/rtcore.h>
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdint>
using namespace std;
#include "sea.hpp"
float length(V a){return len(a);}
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
 if(k==8||k==11){
   V p=s.p;
   float i=p.z*4.67f+.23f*p.y;
   n=unit(n+V{.006f*cosf(7*i),.013f*sinf(p.x*5-p.y*4+p.z),.014f*sinf(i*.41f+5*p.x)});
 }
 if(facing>0)n=n*(-1);
 s.n=n;s.c=c;s.k=k;
}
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
 if(h.kind==20){
    s.ao=1;s.sky=.6f;s.n=n;
    if(n.z<0)s.n=-n;
    return s;
 }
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
 float mu=sat(dot(d,l.sun)),up=sqrtf(sat(d.z*1.53f));
 V a=mix(l.horizon,l.zenith,up);
 float g=1/(1+54*(1-mu));
 float x=d.x/(.16f+max(.01f,d.z)),y=d.y/(.16f+max(.01f,d.z));
 float clouds=fb(x*1.68f+31+l.cy*.036f,y*2.62f-4);
 if(l.mode==2){
    a=a*(.32f+.87f*smooth(2.51f*clouds-.69f));
    a=a+V{.095f,.12f,.167f}*sat((.62f-clouds)*4.f)*(.6f+g);
 }else{
    a=mix(a,l.horizon,sat(4.66f*clouds-2.40f)*up*.77f);
 }
 a=a+l.solar*(.32f*g+1.32f*sq(sq(g)));
 float hill=.004f+.026f*fb(8*d.x+3,7*d.y+2)+.009f*sinf(d.y*8+d.x*5);
 if(l.mode==2){
    float x=d.x*1.16f/(.28f+max(.01f,d.z)),y=d.y*1.78f/(.28f+max(.01f,d.z));
    float layer=fb(x+l.cy*.046f,1.836f*y+.176f*l.cy);
    float silver=smooth((.52f-layer)*5.36f);
    V edge=V{.187f,.272f,.369f}*silver*(.4f+.6f*sqrtf(mu));
    a=a*.612f+edge*sat(d.z*19);
 }
 if(d.z<hill&&l.mode!=2)a=mix(a,l.ambient*.63f,.32f+.42f*smooth((hill-d.z)*36.f));
 return a;
}
bool cast_scene=false;
V ocean(Sample s,Light &l){
 V p=s.p,n=s.n;
 V out=unit(s.d-n*(2*dot(s.d,n)));
 V ray=out;ray.z=max(.032f,ray.z);

 V reflected=air(ray,l);
 float margin=1;
 if(s.dist<456){
    Sample m=trace(p+n*.005f,out,1,0,false);
    if(m.k>=0&&m.k!=20){
        float lit=sat(dot(m.n,l.sun));
        reflected=m.c*(l.ambient*.65f+l.solar*(.39f*lit));
        margin=smooth(m.dist*.65f);
    }
 }
 if(l.mode==2)margin=sqrtf(margin);
 float r=.041f+.719f*powf(1-sat(-dot(n,s.d)),4.15f);
 float light=clearpath(p+n*.009f,l.sun,239)?1.f:.14f;
 float sun=sat(dot(unit(out),l.sun));
 float glint=powf(sun,49)*.13f+powf(sun,469)*.44f;
 V deep=V{.018f,.119f,.132f}*(l.ambient+l.solar*(.44f*sat(dot(l.sun,n))*light));
 deep=deep*(.74f+.26f*margin);
 V result=mix(deep,reflected,r)+l.solar*light*glint;
 if(cast_scene && p.x>-1&&p.x<5.3&&p.y<-.94&&p.y>-6.62){
    V down=unit(s.d*.75f-n*.313f);
    Sample wet=trace(s.p-n*.003f,down,0,0,false);
    if(wet.k>=0&&wet.k!=20&&wet.dist<2.3f)
       result=mix(result,wet.c*V{.49f,.99f,.96f},.77f*expf(-.91f*wet.dist));
 }
 float froth=s.c.x+sat(s.c.y*(1-margin)*.19f);
 result=mix(result,l.ambient*V{1.01f,1.42f,1.48f}+l.solar*(light*.47f),sat(froth));
 return mix(result,l.horizon,.79f*(1-expf(-l.haze*s.dist*.48f)));
}
V shade(Sample s,Light &l,int ns){
 V n=s.n,c=s.c,p=s.p;
 if(s.k<0)return air(s.d,l);
 if(s.k==20)return ocean(s,l);
 V d=unit(l.sun);
 float nd=sat(dot(n,d)),sh=0;
 if(nd>0)for(int i=0;i<ns;i++){
   float t=i*2.39996f,k=l.soft*sqrtf((i+.4f)/ns);
   V ray=unit(d+V{cosf(t)*k,sinf(t)*k,.52f*k*sinf(2*t)});
   if(clearpath(p+n*.0016f,ray,2650))sh+=1.f/ns;
 }
 float noise=rnd(int(227*p.x+31*p.z)+int(311*p.y+151*p.z)*591);
 float ao=s.ao,a=.195f+.52f*ao+.45f*s.sky;
 if(s.k==4||s.k==0||s.k==1)a*=.918f+.115f*noise;
 if(s.k==9||s.k==10)a*=.733f+.432f*noise;
 V col=c*(l.ambient*((.65f+.41f*sat(n.z))*a)+V{.18f,.12f,.076f}*(ao*(1-n.z)*l.ambient.x));
 col=col+c*l.solar*(sh*nd*.805f);
 if(s.k==3){
    col=col+c*l.solar*(.22f*sat(-dot(n,d))+.072f);
 }
 if(s.k==1||s.k==2){
    float wet=sat(1.f-p.z/.22f);
    col=col*(1-.21f*wet)+V{.054f,.074f,.082f}*(wet*sat(n.z+.58f));
 }
 if(s.k==11){
    col=col*.68f+l.solar*(1.32f*sh*powf(sat(dot(n,unit(d-s.d))),40));
 }
 if(s.k==6)return V{6,2.19f,.52f};
 float haze=1-expf(-l.haze*max(0.f,s.dist-l.opening));
 return mix(col,l.horizon*.41f,haze);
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


// A nonuniform ocean grid follows the subject. Light foam is tied to wave
// crests. The camera may approach the hull without magnifying the far mesh.
vector<Vert> swell;vector<Tri> ocean_faces;
extern "C" void ocean_grid(int mode,float L,float t,int n){
 Tide field(mode,L);cast_scene=abs(L-8.30f)<.01f;
 int w=2*n+1;
 swell.resize(w*w);ocean_faces.resize(2*(w-1)*(w-1));
 auto coord=[&](int i){
    float f=float(i-n)/n;
    return L*.75f*f+float(f*abs(f))*11.f+1180*powf(f,17);
 };
 #pragma omp parallel for
 for(int i=0;i<w;i++)for(int j=0;j<w;j++){
    int a=i*w+j;
    float x=coord(j),y=coord(i);
    State z=field.eval(x,y,t);
    float lace=fb(x*2.f-.72f*t,y*4.f+.34f*t);
    if(cast_scene){
       float dt=t-1.32f,am=smooth(dt*3)*expf(-max(0.f,dt)*1.16f);
       float r=dist(x-2.07f,y+4.357f);
       float w=r-1.48f-.91f*dt;
       float ring=am*expf(-w*w*12.f);
       z.z+=.064f*ring*cosf(w*19.2f);
       z.foam+=1.16f*ring;
    }
    swell[a]={{x,y,z.z},Z,0,0,{(mode==2?1.16f:.36f)*z.foam*sat(3.12f*lace-1.01f),.095f*lace,0},X,1};
    if(i<w-1&&j<w-1){
       int k=2*(i*(w-1)+j);
       ocean_faces[k]={a,a+1,a+1+w};ocean_faces[k+1]={a,a+1+w,a+w};
    }
 }
 #pragma omp parallel for
 for(int i=0;i<w;i++)for(int j=0;j<w;j++){
    int a=i*w+j;
    V x=swell[a+(j<w-1)].p-swell[a-(j>0)].p;
    V y=swell[a+(i<w-1)*w].p-swell[a-(i>0)*w].p;
    swell[a].n=unit(cross(x,y));
 }
 geometry(swell.size(),ocean_faces.size(),20,swell.data(),ocean_faces.data());
}

// Metric probes use exactly the meshes submitted to the renderer.
extern "C" void probe(int n,V* origin,V* dir,float* distance){
 #pragma omp parallel for
 for(int i=0;i<n;i++){
   V o=origin[i], d=dir[i];
   RTCRayHit h{};
   h.ray={o.x,o.y,o.z,.00005f,d.x,d.y,d.z,0,400.f,~0u,0,0};
   h.hit.geomID=RTC_INVALID_GEOMETRY_ID;
   rtcIntersect1(scene,&h);
   distance[i]=h.ray.tfar;
 }
}
