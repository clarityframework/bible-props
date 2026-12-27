// Deterministic daylight and point-source study of the exported glTF geometry.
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
V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
float length(V a) { return sqrtf(dot(a, a)); }
V unit(V a) { return a / max(1.e-12f, length(a)); }
V mix(V a, V b, float t) { return a + (b - a) * t; }
float sat(float x) { return clamp(x, 0.f, 1.f); }
float sq(float x) { return x * x; }
float fract(float x) { return x - floorf(x); }
constexpr V WHITE = {1, 1, 1};
struct Texture {
  int n,h;
  unsigned char *p;
  V pixel(int x, int y) {
    int i = 3 * ((x % n) + (y % h) * n);
    return V{float(p[i]), float(p[i + 1]), float(p[i + 2])} / 255.f;
  }
  V get(float u, float v) {
    float x = fract(u) * n + n - .5f, y = fract(v) * h + h - .5f;
    return mix(mix(pixel(x, y), pixel(x + 1, y), fract(x)),
               mix(pixel(x, y + 1), pixel(x + 1, y + 1), fract(x)), fract(y));
  }
} maps[22];
struct Vert {
  V p, n;
  float u, v;
  V c;
  V t;
  float s;
};
struct Tri {
  int i, j, k;
};
struct Shape {
  Vert *v;
  Tri *f;
  int kind;
};
RTCDevice device;
RTCScene scene;
vector<Shape> objects;
extern "C" void start() {
  if (!device)
    device = rtcNewDevice("threads=4");
  if (scene)
    rtcReleaseScene(scene);
  scene = rtcNewScene(device);
  objects.clear();
}
extern "C" void texture(int index, int n, int h,unsigned char *p) { maps[index] = {n,h, p}; }
extern "C" void geometry(int nv, int nf, int kind, Vert *v, Tri *f) {
  auto g = rtcNewGeometry(device, RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, v, 0, sizeof(Vert), nv);
  rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, f, 0, sizeof(Tri), nf);
  rtcCommitGeometry(g);
  rtcAttachGeometry(scene, g);
  rtcReleaseGeometry(g);
  objects.push_back({v, f, kind});
}
extern "C" void commit() { rtcCommitScene(scene); }
bool clearpath(V p, V d, float t = 350) {
  RTCRay ray = {p.x, p.y, p.z, .00086f, d.x, d.y, d.z, 0, t, ~0U, 0, 0};
  rtcOccluded1(scene, &ray);
  return ray.tfar >= 0;
}
extern "C" int clear(int n, V *p, float h) {
  int count = 0;
  for (int i = 0; i < n; i++)
    if (!clearpath(p[i], {0, 0, 1}, h))
      ++count;
  return count;
}
int pass = 1, place = 0;
extern "C" void revision(int i, int j) {
  pass = i;
  place = j;
}
struct Sample {
  V p, n, c, d;
  float dist, ao, sky;
  int k, object;
};
void material(Sample &s, int k, float u, float v, V n, V T, V c, float sign) {
  float facing = dot(n, s.d);
  if (k == 0) {
    V a = maps[0].get(u,v);
    c=c*a*a;
    V b=maps[1].get(u,v)*2.f-WHITE;
    b=mix(V{0,0,1},b,.61f);
    V B = unit(cross(n, T));
    T = cross(B, n);
    n = unit(n * b.z + T * b.x + B * (sign * b.y));
  }
  if (k == 8 || k == 11) {
    V p = s.p;
    float i = p.z * 4.67f + .23f * p.y;
    n = unit(n + V{.006f * cosf(7 * i), .013f * sinf(p.x * 5 - p.y * 4 + p.z),
                   .014f * sinf(i * .41f + 5 * p.x)});
  }
  if (facing > 0)
    n = n * (-1);
  s.n = n;
  s.c = c;
  s.k = k;
}
unsigned hash32(unsigned x) {
  x ^= x >> 16;
  x *= 0x7feb352dU;
  x ^= x >> 15;
  x *= 0x846ca68bU;
  x ^= x >> 16;
  return x;
}
float rnd(int i) { return (hash32(i) & 0xffffff) / 16777216.f; }
const float PI = 3.14159265f;
Sample trace(V o, V d, int seed, int quality, bool indoor) {
  Sample s = {};
  s.d = d;
  RTCRayHit ray = {};
  ray.ray = {o.x, o.y, o.z, .001f, d.x, d.y, d.z, 0, 24500, ~0U, 0, 0};
  ray.hit.geomID = RTC_INVALID_GEOMETRY_ID;
  rtcIntersect1(scene, &ray);
  if (ray.hit.geomID == RTC_INVALID_GEOMETRY_ID) {
    s.k = -1;
    s.dist = 24500;
    return s;
  }
  s.object = int(ray.hit.geomID);
  Shape h = objects[ray.hit.geomID];
  Tri f = h.f[ray.hit.primID];
  Vert a = h.v[f.i], b = h.v[f.j], c = h.v[f.k];
  float u = ray.hit.u, v = ray.hit.v, w = 1 - u - v;
  s.dist = ray.ray.tfar;
  s.p = o + d * s.dist;
  V n = unit(a.n * w + b.n * u + c.n * v);
  material(s, h.kind, a.u * w + b.u * u + c.u * v, a.v * w + b.v * u + c.v * v, n,
           a.t * w + b.t * u + c.t * v, a.c * w + b.c * u + c.c * v, a.s);
  if (dot(n, d) > 0)
    n = n * (-1);
  V A = unit(cross(n, abs(n.z) < .8f ? V{0, 0, 1} : V{1, 0, 0})), B = cross(n, A);
  int count = quality;
  if (s.dist > 95 && count > 0)
    count = max(2, count / 3);
  float ao = 0, sky = 0;
  float phase = rnd(seed);
  for (int i = 0; i < count; i++) {
    float k = (i + .5f) / count, t = (phase + i * .61803398875f) * 2 * PI;
    V l = n * sqrtf(1 - k) + (A * cosf(t) + B * sinf(t)) * sqrtf(k);
    if (clearpath(s.p, l, indoor ? .43f : 1.48f)) {
      ao += 1;
      if (l.z > 0 && !indoor && clearpath(s.p, l, 16))
        sky += l.z;
    }
  }
  s.ao = count ? ao / count : 1;
  s.sky = count ? sky / count : .41f;
  return s;
}
struct View {
  V origin, at;
  float fov;
};
vector<Sample> buf;
V eye;
int W, H, AA;
extern "C" void prepare(int width, int height, int quality, int samples, int interior, View *view) {
  W = width;
  H = height;
  AA = samples;
  buf.resize(W * H * AA);
  eye = view->origin;
  V L = unit(view->at - eye), R = unit(cross(L, V{0, 0, 1})), U = cross(R, L);
  float scale = 2 * tanf(view->fov * PI / 360.f) / W;
#pragma omp parallel for schedule(dynamic, 4)
  for (int j = 0; j < H; j++)
    for (int i = 0; i < W; i++)
      for (int k = 0; k < AA; k++) {
        int id = (i + j * W) * AA + k;
        float a = (k + .5f) / AA, b = fract(k * .61803399f + .5f * (1 - (AA - 1) * .61803399f));
        V d = unit(L + R * ((i + a - W * .5f) * scale) + U * ((H * .5f - j - b) * scale));
        buf[id] = trace(eye, d, id, quality, interior);
      }
}
extern "C" void counts(int *out) {
  for (auto &h : buf)
    if (h.k >= 0)
      ++out[h.object];
}
struct Light {V sun, solar, ambient; float exposure, t;};
struct Wave {float x,y,amp,omega,phase;};
V *env;
int sizeX;
Wave *waves;
extern "C" void set_env(V* e,int w,Wave* data){env=e;sizeX=w;waves=data;}
float smooth(float x){x=sat(x);return x*x*(3-2*x);}
float noise(float x,float y){
 int i=floorf(x), j=floorf(y);float u=smooth(x-i),v=smooth(y-j);
 int a=(unsigned)i+1769u*(unsigned)j;
 return (rnd(a)*(1-u)+rnd(a+1)*u)*(1-v)+(rnd(a+1769)*(1-u)+rnd(a+1770)*u)*v;
}
float grain(float x,float y){
 return .51f*noise(x,y)+.26f*noise(1.74f*x+y,1.74f*y-x)+.151f*noise(4.23f*y,4.23f*x)+.079f*noise(8.74f*x,8.74f*y);
}
V sky(V d, Light& l) {
 float x=(.5f+atan2f(d.x,d.y)/2.f/PI)*sizeX,y=(.5f-asinf(clamp(d.z,-.999f,.999f))/PI)*sizeX*.5f;
 int i=int(x)%sizeX,j=int(y)*sizeX,u=(i+1)%sizeX;
 V c=mix(mix(env[j+i],env[j+u],fract(x)),mix(env[j+sizeX+i],env[j+sizeX+u],fract(x)),fract(y));
 float a=1.f-dot(d,l.sun);
 return c+l.solar*(.043f*expf(-a*154.f)+.55f*expf(-a*3600.f)+8.f*smooth((.000013f-a)/.000004f));
}
// The low layer integrates the delivered exponential density along a finite ray.
V haze(V c,V o,V d,float far,Light& l){
 float b=place==0?.000453f:place==1?.000279f:.000187f;
 float a=1.f-expf(-far*b);
 V dust=place==0?V{.81f,.542f,.368f}:place==1?V{.666f,.719f,.71f}:V{.872f,.749f,.657f};
 c=mix(c,dust,a);
 if(place==0){
  float depth=min(198.f,far),H=.777f;
  float za=max(0.f,o.z),zb=max(0.f,o.z+d.z*depth);
  float bank=abs(za-zb)>.0001f?(expf(-za/H)-expf(-zb/H))*H*depth/(zb-za):expf(-za/H)*depth;
  V p=o+d*(depth*.5f);
  bank*=.82f+.31f*noise(.132f*p.x-.028f*l.t,p.y*.212f)+.091f*sin(.151f*p.y+.095f*p.x-.113f*l.t);
  if(pass>=2)bank*=1.317f;
  c=mix(c,V{.717f,.591f,.496f},1.f-expf(-.031f*bank));
 }
 return c;
}
V wave(V p,float t,float distance){
 float x=p.x,y=p.y;
 if(place==1)y+=.48f*t+.079f*sinf(.76f*x+.96f*y+.36f*t);
 V n={0,0,1};
 if(pass>=2) {
  float u=x, v=y;
  x+=1.43f*grain(u*1.216f-.18f*t,v*1.452f)+.311f*cos(.826f*u+.622f*v);
  y+=1.14f*grain(v*1.124f,u*1.03f+.19f*t)+.166f*sin(.733f*u+1.81f*v);
 }
 float detail=442.f/(6+distance);
 for(int i=0;i<19;i++){
   auto w=waves[i];float k=sqrtf(w.x*w.x+w.y*w.y);
   float signal=sat(1.78f-k/(detail+.014f));
   if(signal>0){
    float a=w.amp*cosf(w.x*x+w.y*y-w.omega*t+w.phase)*signal;
    n.x-=w.x*a;n.y-=w.y*a;
   }
 }
 if(place==0){
   float a=.346f*y+.728f*x+2.712f*.74f*t+.65f*sinf(.69f*y+.22f*x+.81f*t*.74f);
   if(pass>=2){
   a+=.689f*sin(.53f*y+.32f*x+.12f*t)+.527f*sin(.223f*x-.43f*y-.235f*t);
   float fade=sat(28.f/(distance+.01f));
   float j=.025f*fade*cos(9.13f*x+4.631f*y+2.51f*t+.367f*cos(6.1f*y-.141f*t));
   n.y+=j;
   n.x+=.47f*j-.014f*fade*sin(8.446f*y-5.2f*x+1.61f*t);
  }
  float h=.033f*(sinf(a)+.58f*sinf(2*a+.12f)+.285f*sinf(3*a+.42f));
   if(pass>=2){
    float strength=sat(26.f/distance);
    h*=strength*.52f;
    n.y+=.024f*strength*cos(15.621f*x+4.23f*y+2.16f*t+sin(.345f*y-.351f*x));
    n.x+=.016f*strength*sin(12.53f*y-4.33f*x+.896f*t);
   }
   n.x+=h;n.y+=.37f*h;
 }else {
   if(pass>=2){
    x+=.196f*sin(.727f*y+.041f*x)+.073f*cos(2.35f*y);
    n.y+=.022f*sin(2.18f*y-1.552f*x+2*noise(3*y,x))*sat(38.f/distance);
   }
   n.x+=.016f*sinf(4.7f*x+1.09f*y+1.83f*t+.67f*cos(1.2f*y));
 }
 return unit(n);
}
V shade(Sample s,Light&l,int ns){
 V n=s.n,p=s.p,c=s.c;
 if(s.k<0)return sky(s.d,l);
 V sun=l.sun;
 float sh=0;
 if(dot(n,sun)>0||s.k==5){
  for(int i=0;i<ns;i++){
   float a=i*2.39996f,r=.005f*sqrtf((i+.35f)/ns);
   V d=unit(sun+V{cosf(a)*r,sinf(a)*r,.63f*r*cosf(a+.52f)});
   if(clearpath(p+n*.0017f,d,7200))sh+=1.f/ns;
  }
 }
 float ao=.263f+.691f*s.ao+.134f*s.sky;
 if(s.k==15){
  V w=wave(p,l.t,s.dist);
  V d=unit(s.d-w*(2*dot(s.d,w)));
  d.z=max(.0001f,d.z);d=unit(d);
  Sample q=trace(p+V{0,0,1}*.0018f,d,0,0,false);
  V env=(q.k<0||q.k==15)?sky(d,l):haze(q.c*(l.ambient*.76f+l.solar*(.71f*sat(dot(q.n,sun)))),p,d,q.dist,l);
  float spec=powf(sat(dot(d,sun)),963.f)*sh;
  float f=.047f+.715f*powf(1.f-sat(-dot(w,s.d)),4.23f);
  V water=c*(l.ambient*.451f+l.solar*(.643f*sh*sat(dot(w,sun))));
  if(place==0) {
   env=mix(env,V{.361f,.378f,.431f},smooth((s.dist-46.f)/345.f)*.81f);
   water=water*V{.625f,.921f,1.16f};
  }
  if(pass>=2) {
    if(place==0){
      water=water*V{.552f,.931f,1.12f};
      spec*=1.281f;
      f=.043f+.74f*powf(1.f-sat(-dot(w,s.d)),4.8f);
    }else{
      float flow=grain(p.x*.947f,p.y*.351f+l.t*.215f);
      water=water*V{1.23f,1.25f,.876f}*(.643f+.87f*flow);
      f=.045f+.613f*powf(1.f-sat(-dot(w,s.d)),4.67f);
    }
  }
  V col=mix(water,env,f)+l.solar*(.294f*spec);
  return haze(col,eye,s.d,s.dist,l);
 }
 if(s.k==24){
   float x=p.x,y=p.y;
   float f=grain(x*3.47f,y*3.47f);
   float a=noise(x*.195f,y*.196f);
   float grainy=grain(x*116.32f+3*p.z,y*113.36f);
   float near=sat(23.f/(1+s.dist));
   c=c*(.815f+.376f*a+near*(.53f*(f-.5f)+.592f*(grainy-.5f)));
   if(place==1)c=c*V{.741f,.817f,.81f};
   if(pass>=2) {
     float seam=grain(x*1.73f,y*1.28f);
     float j=grain(x*21.36f+.71f,y*28.549f);
     float stone=smooth((j-.517f)*5.7f);
     float b=grain(x*38.21f+.42f,y*39.457f);
     float strength=place==2?.85f:place==0?.65f:.51f;
     c=c*(1.f+near*strength*(stone*.349f-.211f+.873f*(seam-.5f)+.843f*(b-.5f)));
     n=unit(n+V{j-.5f,b-.5f,0}*(.41f*near));
     if(place==1) {
       float t=smooth((p.z+.057f)/.72f);
       c=c*mix(V{.344f,.298f,.211f},V{.881f,.836f,.679f},t);
       float bush=smooth((noise(x*.713f,y*.743f)+.31f*seam-.516f)*3.71f)*smooth((s.dist-13.f)/3.2f)*smooth((9.1f-p.z)*.25f);
       c=mix(c,V{.127f,.154f,.041f}*(.161f+1.429f*grainy),bush*.664f);
     }
     if(place==2) {
       float t=smooth((s.dist-18)/29);
       float height=p.z+.013f*x+.073f*y;
       float e=.996f*height+3.21f*noise(height*.152f,.012f*x)+2.07f*grain(x*.074f,y*.101f)+.94f*grainy;
       float fault=grain(x*.496f+p.z*.169f,y*.629f-p.z*.34f);
       float band=smooth((cos(e)-.283f)*2.38f);
       float albedo=.463f+.43f*noise(.461f*x+.364f*y,.753f*p.z)+.113f*sin(e*.392f)-.125f*band+.538f*fault;
       c=mix(c,V{.522f,.336f,.188f}*(.76f+.402f*grain(.021f*x+.063f*height,y*.034f)),t*.69f);
       c=c*(1-t+t*albedo);
       n=unit(n+V{.153f*(grainy-.5f),.111f*(seam-.5f),-.131f*band}*t);
     }
   }
   if(place==2){
    float line=.61f+.26f*noise(x*.173f+p.z*1.11f,y*.051f)+.061f*cos(p.z*2.41f+x*.041f);
    c=c*V{.76f,.84f,.916f}*(.49f+.48f*line+.216f*f);
   }
 }
 if(s.k==13)c=c*(.94f+.12f*noise(p.x*52.f+p.z*8.f,p.y*61.f));
 float nd=sat(dot(n,sun));
 if(place==2 && s.k==24){
   nd=nd*(.342f+.658f*sat(1.28f*n.z));
   c=c*(.688f+.337f*max(0.f,n.z));
 }
 if(s.k==5)nd=.26f+.6f*abs(dot(n,sun));
 V indirect=l.ambient*(ao*(.57f+.39f*sat(n.z)))+V{.059f,.041f,.029f}*(ao*(1-n.z));
 V col=c*(indirect+l.solar*(nd*sh));
 if(place==0 && s.k!=24 && s.k!=15)col=col+c*V{.221f,.178f,.15f}*ao;
 if(s.k==24 && place==0 && p.z<.41f)col=col*mix(V{.62f,.68f,.817f},WHITE,smooth((p.z-.03f)/.38f));
 return haze(col,eye,s.d,s.dist,l);
}

float tone(float x) {
  x = max(0.f, x);
  return sat((x * (2.51f * x + .03f)) / (x * (2.43f * x + .59f) + .14f));
}
extern "C" void render(Light *l, int shadows, unsigned char *res) {
#pragma omp parallel for schedule(dynamic, 8)
  for (int j = 0; j < H; j++)
    for (int i = 0; i < W; i++) {
      V col = {};
      int id = j * W + i;
      for (int k = 0; k < AA; k++)
        col = col + shade(buf[id * AA + k], *l, shadows);
      col = col * (l->exposure / AA);
      for (int m = 0; m < 3; m++)
        res[3 * id + m] = (uint8_t)(.5f + 255 * powf(tone((&col.x)[m]), 1 / 2.2f));
    }
}

extern "C" void distances(int n, V *p, V *d, float *out) {
  for (int i = 0; i < n; i++) {
    RTCRayHit r = {};
    r.ray = {p[i].x, p[i].y, p[i].z, .0001f, d[i].x, d[i].y, d[i].z, 0, 24500, ~0U, 0, 0};
    r.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene, &r);
    out[i] = r.ray.tfar;
  }
}

// The audit uses the same acceleration structure and instance mesh order
// as rendering. A miss is never treated as occluded ground.
extern "C" void identify(int n, V *p, V *d, float *out, int *id) {
#pragma omp parallel for schedule(static)
  for (int i = 0; i < n; i++) {
    RTCRayHit r = {};
    r.ray = {p[i].x, p[i].y, p[i].z, .0001f, d[i].x, d[i].y, d[i].z, 0, 24500, ~0U, 0, 0};
    r.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene, &r);
    out[i] = r.ray.tfar;
    id[i] = r.hit.geomID == RTC_INVALID_GEOMETRY_ID ? -1 : int(r.hit.geomID);
  }
}
