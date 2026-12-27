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
  int n, h;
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
} maps[1024];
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
extern "C" void texture(int index, int n, int h, unsigned char *p) { maps[index] = {n, h, p}; }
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
  RTCRay ray = {p.x, p.y, p.z, .000022f, d.x, d.y, d.z, 0, t, ~0U, 0, 0};
  rtcOccluded1(scene, &ray);
  return ray.tfar >= 0;
}
struct Sample {
  V p, n, c, d;
  float dist, ao, sky;
  int k, object;
};
struct Coat {
  int base, nm;
  float rough, metal;
  int role;
};
Coat coats[1024];
extern "C" void paint(int i, int base, int nm, float rough, float metal, int role) {
  coats[i] = {base, nm, rough, metal, role};
}
void material(Sample &s, int k, float u, float v, V n, V T, V c, float sign) {
  Coat M = coats[k];
  s.k = k;
  if (M.base >= 0) {
    V b = maps[M.base].get(u, v);
    c = c * (b * b * mix(WHITE, b, .29f));
  }
  if (M.nm >= 0 && length(T) > .25f) {
    V t = unit(T - n * dot(n, T)), b = cross(n, t) * sign;
    V a = maps[M.nm].get(u, v) * 2 - WHITE;
    n = unit(n * max(.25f, a.z) + (t * a.x + b * a.y) * .71f);
  }
  s.n = dot(n, s.d) > 0 ? n * (-1) : n;
  s.c = c;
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
  ray.ray = {o.x, o.y, o.z, .0001f, d.x, d.y, d.z, 0, 24500, ~0U, 0, 0};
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
    if (clearpath(s.p, l, indoor ? .070f : 1.48f)) {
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
float smooth(float x) {
  x = sat(x);
  return x * x * (3 - 2 * x);
}
float noise(float x, float y) {
  int i = floorf(x), j = floorf(y);
  float u = smooth(x - i), v = smooth(y - j);
  int a = (unsigned)i + 1769u * (unsigned)j;
  return (rnd(a) * (1 - u) + rnd(a + 1) * u) * (1 - v) + (rnd(a + 1769) * (1 - u) + rnd(a + 1770) * u) * v;
}
float grain(float x, float y) {
  return .51f * noise(x, y) + .26f * noise(1.74f * x + y, 1.74f * y - x) +
         .151f * noise(4.23f * y, 4.23f * x) + .079f * noise(8.74f * x, 8.74f * y);
}
float tone(float x) {
  x = max(0.f, x);
  return sat((x * (2.51f * x + .03f)) / (x * (2.43f * x + .59f) + .14f));
}
// A projected window or door opening. Offset is measured on the object plane.
// Rays through the opening still have to clear all material between the point and sky.
struct Beam {
  V sun, rgb, fill, origin, axis;
  float span, low, high, bar, pattern, ev;
};
float window(V p, const Beam &l) {
  V t = p - l.origin;
  t = t - l.sun * (t.z / l.sun.z);
  float u = dot(t, l.axis) / l.span, v = dot(t, cross(V{0, 0, 1}, l.axis)) / l.span;
  float d = min(u - l.low, l.high - u);
  if (l.pattern == 1)
    d = min(d, abs(u - .16f) - .023f);
  if (l.pattern == 2)
    d = min(d, abs(v + .19f) - .016f);
  if (l.pattern == 3)
    d = max(d, min(u - .25f, .31f - u));
  if (l.pattern == 4)
    d = min(d, .25f - v - .32f * u);
  if (l.pattern == 5)
    d = min(d, .19f - v + .36f * u);
  return smooth(.5f + d / l.bar);
}
V shade(Sample s, const Beam &l) {
  if (s.k < 0)
    return V{.004f, .006f, .008f};
  V n = s.n;
  auto m = coats[s.k];
  float x = s.p.x, y = s.p.y, z = s.p.z;
  float a = grain(155 * x + 11 * y, 159 * y - 27 * x), b = grain(720 * x + 117 * z, 730 * y + 217 * z);
  float g = grain(11 * x, 13 * y);
  float w = grain(6 * x + 4 * y, y * 64 + g * 3.2f);
  float board = fract(y / .186f + .36f);
  if (m.role == 2) {
    float fleck = sin(79 * w + 13 * g + 23 * x);
    s.c = s.c * (.27f + .73f * g + .35f * w + .24f * a + .102f * fleck + .193f * b) *
          (.41f + .59f * smooth(min(board, 1 - board) * 132));
  } else if (m.role == 3) {
    s.c = s.c * (.22f + a * .62f + b * .44f + g * .57f);
    n = unit(n + V{.15f * (b - .5f), .12f * (a - .5f), 0.f});
  } else if (m.role == 4) {
    s.c = s.c * (.78f + .22f * b + .17f * g);
  } else if (m.role == 5) {
    s.c = s.c * (.65f + .51f * b + .23f * w);
  }
  float d = dot(n, l.sun), h = window(s.p, l);
  float lit = h > .001f && d > 0 && clearpath(s.p + n * .000019f, l.sun) ? h : 0;
  float rim = powf(1 - sat(-dot(n, s.d)), 3);
  float ao = .35f + .65f * s.ao;
  V L = l.fill * (ao * (.47f + .45f * max(0.f, n.z) + .09f * abs(n.y))) +
        V{.025f, .013f, .009f} * (ao * (1 - n.z));
  float gloss = 1 - m.rough;
  float shine = powf(sat(dot(n, unit(l.sun - s.d))), 10 + 72 * gloss);
  V tint = mix(WHITE, s.c, m.metal);
  V refl = n * (-2 * dot(n, s.d)) + s.d;
  float strip = .048f + .72f * powf(sat(dot(refl, unit(V{-.31f, .22f, 1.f}))), 11.f);
  float edge = powf(sat(dot(refl, unit(V{.53f, -.83f, .40f}))), 5.f);
  V metal =
      V{.64f, .69f, .80f} * (.101f + strip + edge * .52f) + l.rgb * (sat(.8f * shine + .16f * rim) * lit);
  V direct = l.rgb * (lit * sat(d) * (.37f + .63f * ao));
  if (m.role == 2 || m.role == 3) {
    float streak = noise(x * 17, y * 825 + 3.2f * w);
    s.c = s.c * (.85f + .38f * streak);
  }
  if (m.role == 0)
    L = L + V{.057f, .058f, .052f} * ao;
  if (m.role == 5)
    L = L + V{.181f, .119f, .049f} * ao;
  V c = s.c * (L + direct) * (1 - .41f * m.metal) +
        tint * (metal * m.metal * ao + l.rgb * (lit * shine * (.008f + .114f * gloss)));
  return c + V{.00073f, .00115f, .00189f};
}
extern "C" void render(Beam *l, unsigned char *res, int *labels) {
#pragma omp parallel for schedule(dynamic, 8)
  for (int j = 0; j < H; j++)
    for (int i = 0; i < W; i++) {
      int id = j * W + i;
      V col = {};
      for (int k = 0; k < AA; k++)
        col = col + shade(buf[id * AA + k], *l);
      labels[id] = buf[id * AA].k;
      col = col * (l->ev / AA);
      for (int k = 0; k < 3; k++)
        res[3 * id + k] = (uint8_t)(.5f + 255 * powf(tone((&col.x)[k]), 1 / 2.2f));
    }
}
