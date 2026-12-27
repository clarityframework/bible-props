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
  V zenith, horizon;
  float haze, clouds, inside, span_rad;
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

float weather(float x, float y) {
  return .49f * noise(x, y) + .265f * noise(x * 1.91f + y * .23f, y * 1.96f - x * .23f) +
         .141f * noise(x * 3.97f, y * 4.71f) + .079f * noise(x * 9 - y, y * 9 + x) +
         .039f * noise(21 * x, 21 * y);
}
V sky(V d, const Beam &l) {
  float a = sat(d.z);
  float c = dot(d, l.sun);
  float fall = expf(-a * 6.3f);
  float g = weather(d.x * 4 / (a + .155f) + 22.5f, l.clouds + 3.61f * d.y / (a + .132f));
  float edge = smooth((g - .425f) * 5) * smooth(a * 15);
  V hue = mix(l.zenith, l.horizon, fall);
  V cloud = mix(l.zenith, l.horizon, sat(.7f + .35f * fall + .25f * (g - .5f)));
  hue = mix(hue, cloud, edge * .48f);
  float disc = l.span_rad > 0 ? smooth(.5f + (c - cosf(.5f * l.span_rad)) * 175000.f)
                              : smooth((c - .999924f) * 21900);
  float glow = powf(sat(c), 36.f) * .104f + powf(sat(c), 498) * .29f + disc * 3.7f;
  return hue * (.69f + .3f * sat(c)) + l.rgb * glow;
}
V shade(Sample s, const Beam &l) {
  if (s.k < 0)
    return sky(s.d, l);
  auto m = coats[s.k];
  int k = m.role;
  V n = s.n;
  float x = s.p.x, y = s.p.y, z = s.p.z;
  float u = fabsf(n.x) > .73f ? y : x, v = fabsf(n.z) > .54f ? y : z;
  float a = grain(u * 1.63f + z * .41f, v * 1.57f), b = grain(59 * u, 59 * v), c = noise(225 * u, 225 * v);
  V extra = {0, 0, 0};
  if (k == 10) {
    float scale = 1 / (1 + .056f * s.dist);
    float p = noise(1.82f * x, 13.4f * y + 3 * a), q = grain(x * 3.57f - 1.f, y * 27.3f + 2 * a);
    V wave = unit(V{(p - .5f) * .18f, (q - .5f) * .38f, 1});
    V refl = s.d - wave * (2 * dot(s.d, wave));
    float path = powf(sat(dot(unit(V{l.sun.x, l.sun.y, 0}), unit(V{s.d.x, s.d.y, 0}))), 140);
    float shine =
        powf(sat(dot(refl, l.sun)), 237) * (.23f + 2.5f * sq(p)) + path * .16f * smooth((q - .5f) * 6);
    V sea = mix(s.c, sky(refl, l), .09f + .53f * powf(1 - sat(-dot(s.d, wave)), 4));
    sea = sea * (.42f + .71f * p + .28f * q + scale * (c - .5f) * .51f) + l.rgb * shine * .68f;
    return mix(sea, l.horizon * .65f, .4f * sat(s.dist * .0031f));
  }
  if (k == 2 || k == 9 || k == 11) {
    if (k == 2)
      swap(u, v);
    float w = grain(u * 48, v * 3.39f);
    float e = fract(u * 5.4f + .08f * a);
    s.c = s.c * (.55f + .39f * w + .072f * cosf(15 * w + u * 185) + .23f * b + .16f * a + .12f * c);
    if (k != 11)
      s.c = s.c * (.41f + .59f * smooth(min(e, 1 - e) * 138));
    if (k == 9) {
      float j = fract(v * .851f + .054f);
      if (j < .061f)
        s.c = s.c * .38f;
    }
    if (k == 11 && n.z > .6f) {
      s.c = s.c * (.81f + .36f * c);
    }
  } else if (k == 3 || k == 6 || k == 7 || k == 8 || k >= 20) {
    float f = grain(u * 12, v * 11);
    s.c = s.c * (.34f + .57f * a + .51f * f + .32f * b + .155f * c);
    if (k == 3) {
      float rock = grain(.58f * u, .89f * v);
      float crack = fract(3.89f * z + .193f * f + .25f * rock + .09f * sin(u * .97f) + .04f * b);
      float cell = smooth(14 * min(crack, 1 - crack));
      s.c = s.c * (.37f + .1f * cosf(1.34f * f + z * 65 + a * 7) + .41f * b + .116f * c + .54f * rock) *
            (.75f + .25f * cell);
      n = unit(n + V{.081f * (f - .51f), .081f * (rock - .5f), .081f * (a - .5f)});
    }
    if (k == 7)
      s.c = s.c * (.51f + .152f * cosf(5 * f + 3 * b) + .31f * b + .24f * c + .47f * weather(x * 4, y * 2));
    if (k == 7 && s.c.x > .158f)
      s.c = s.c * (1 - .23f * (smooth((abs(x) - .62f) * 18) - smooth((abs(x) - .87f) * 18)));
    if (k == 6 || k == 8) {
      float ux = u / (k == 6 ? .88f : .713f) + a * .025f, uy = v / (k == 6 ? .58f : .34f) + .028f * b;
      float h = fract(ux + floorf(uy) * .497f), p = fract(uy);
      s.c = s.c * (.75f + .32f * rnd(int(floorf(ux + .497f * floorf(uy)) + 523 * floorf(uy))));
      s.c = s.c * (.52f + .48f * smooth(min(min(h, 1 - h), min(p, 1 - p)) * 47));
    }
    if (k >= 20 && fabsf(n.z) < .31f) {
      float base = fract(1.37f * floorf(v / 2.57f));
      float t = fract((u + base) / 1.88f), q = fract(v / 2.57f);
      float door = min(.123f - fabsf(t - .47f), .15f - fabsf(q - .59f));
      float lit = rnd(int(floorf((u + base) / 1.88f) + 143 * floorf(v / 2.57f) +
                          19 * floorf(fabsf(n.x) > .73f ? x : y)));
      if (q < .688f && abs(t - .468f) < .016f && lit < .52f)
        door = -.7f;
      if (door > 0) {
        s.c = s.c * .14f;
        if (k == 20)
          extra = V{1.54f, .414f, .068f} * ((.69f + .31f * a) * (.48f + 1.09f * q) * (.49f + 1.3f * lit));
      } else if (k == 20)
        extra = V{.22f, .065f, .009f} * expf(door * 13);
    }
  } else if (k == 4)
    s.c = s.c * (.73f + .34f * b + .17f * c);
  else if (k == 5)
    s.c = s.c * (.66f + .24f * b + .26f * c + .24f * sinf(816 * x) * sinf(603 * y));
  else if (k == 13)
    s.c = s.c * (.71f + .26f * b + .24f * c);
  else if (k == 14)
    s.c = s.c * (.38f + .57f * b + .64f * c + .42f * a);
  float h = window(s.p, l);
  float d = dot(n, l.sun);
  float lit = d > 0 && h > .001f && clearpath(s.p + n * (.00029f + .000009f * s.dist), l.sun) ? h : 0;
  float ao = .38f + .62f * s.ao;
  float up = sat(n.z);
  V env = l.fill * (ao * (.65f + .44f * up + .27f * s.sky));
  V bounce = l.rgb * V{.026f, .021f, .015f} * (ao * sat(.6f - .39f * n.z) * (.24f + .76f * h));
  float facing = powf(1 - sat(-dot(n, s.d)), 3);
  float shine = powf(sat(dot(n, unit(l.sun - s.d))), 12.f + 32.f * (1 - m.rough));
  if (k == 12 || k == 13)
    env = env * 1.34f;
  float rim = k == 12 || k == 13 ? .24f : .03f;
  V sun = l.rgb * (lit * (sat(d) * (.32f + .68f * ao) + facing * rim));
  V rgb = s.c * (env + bounce + sun) + l.rgb * (lit * shine * (.022f * (1 - m.rough) + .002f)) + extra;
  float haze = 1 - expf(-max(0.f, s.dist - .81f) * l.haze);
  return mix(rgb + V{.00083f, .0012f, .0016f}, mix(l.horizon, l.zenith, .38f),
             haze * (l.inside > .5f ? .069f : .79f));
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
