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
struct Light {
  V sun, rgb, fill;
  float exposure, indoor;
  V lamp, col;
  float power, second;
};
struct Wave {
  float x, y, amp, omega, phase;
};
V *env;
int sizeX;
Wave *waves;
extern "C" void set_env(V *e, int w, Wave *data) {
  env = e;
  sizeX = w;
  waves = data;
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
V sky(V d, Light &l) {
  float x = (.5f + atan2f(d.x, d.y) / 2.f / PI) * sizeX,
        y = (.5f - asinf(clamp(d.z, -.999f, .999f)) / PI) * sizeX * .5f;
  int i = int(x) % sizeX, j = int(y) * sizeX, u = (i + 1) % sizeX;
  V c = mix(mix(env[j + i], env[j + u], fract(x)), mix(env[j + sizeX + i], env[j + sizeX + u], fract(x)),
            fract(y));
  float a = 1.f - dot(d, l.sun);
  return c + l.rgb * (.043f * expf(-a * 154.f) + .55f * expf(-a * 3600.f) +
                      8.f * smooth((.000013f - a) / .000004f));
}
// The low layer integrates the delivered exponential density along a finite ray.
V wave(V p, float t, float distance) {
  float x = p.x, y = p.y;
  if (place == 1)
    y += .48f * t + .079f * sinf(.76f * x + .96f * y + .36f * t);
  V n = {0, 0, 1};
  if (pass >= 2) {
    float u = x, v = y;
    x += 1.43f * grain(u * 1.216f - .18f * t, v * 1.452f) + .311f * cos(.826f * u + .622f * v);
    y += 1.14f * grain(v * 1.124f, u * 1.03f + .19f * t) + .166f * sin(.733f * u + 1.81f * v);
  }
  float detail = 442.f / (6 + distance);
  for (int i = 0; i < 19; i++) {
    auto w = waves[i];
    float k = sqrtf(w.x * w.x + w.y * w.y);
    float signal = sat(1.78f - k / (detail + .014f));
    if (signal > 0) {
      float a = w.amp * cosf(w.x * x + w.y * y - w.omega * t + w.phase) * signal;
      n.x -= w.x * a;
      n.y -= w.y * a;
    }
  }
  if (place == 0) {
    float a =
        .346f * y + .728f * x + 2.712f * .74f * t + .65f * sinf(.69f * y + .22f * x + .81f * t * .74f);
    if (pass >= 2) {
      a += .689f * sin(.53f * y + .32f * x + .12f * t) + .527f * sin(.223f * x - .43f * y - .235f * t);
      float fade = sat(28.f / (distance + .01f));
      float j = .025f * fade * cos(9.13f * x + 4.631f * y + 2.51f * t + .367f * cos(6.1f * y - .141f * t));
      n.y += j;
      n.x += .47f * j - .014f * fade * sin(8.446f * y - 5.2f * x + 1.61f * t);
    }
    float h = .033f * (sinf(a) + .58f * sinf(2 * a + .12f) + .285f * sinf(3 * a + .42f));
    if (pass >= 2) {
      float strength = sat(26.f / distance);
      h *= strength * .52f;
      n.y += .024f * strength * cos(15.621f * x + 4.23f * y + 2.16f * t + sin(.345f * y - .351f * x));
      n.x += .016f * strength * sin(12.53f * y - 4.33f * x + .896f * t);
    }
    n.x += h;
    n.y += .37f * h;
  } else {
    if (pass >= 2) {
      x += .196f * sin(.727f * y + .041f * x) + .073f * cos(2.35f * y);
      n.y += .022f * sin(2.18f * y - 1.552f * x + 2 * noise(3 * y, x)) * sat(38.f / distance);
    }
    n.x += .016f * sinf(4.7f * x + 1.09f * y + 1.83f * t + .67f * cos(1.2f * y));
  }
  return unit(n);
}
V shade(Sample s, Light &l, int ns) {
  if (s.k < 0 && place == 10)
    return sky(s.d, l) * (pass >= 3 ? .8f : 1.f);
  if (s.k < 0)
    return mix(V{.94f, .98f, 1.02f}, V{.18f, .37f, .65f}, sqrtf(sat(s.d.z * 1.23f)));
  Coat m = coats[s.k];
  if (pass >= 2 && m.role == 2 && place == 10) {
    V n = wave(s.p, l.second, s.dist);
    V refl = s.d - n * (2 * dot(n, s.d));
    refl.z = max(.005f, refl.z);
    float k = powf(1.f - sat(-dot(s.d, n)), 4.f);
    V c = sky(unit(refl), l) * (pass >= 3 ? .74f : 1.f);
    float a = 1.f - sat(dot(refl, l.sun));
    return mix(V{.048f, .135f, .165f}, c, .21f + .54f * k) + l.rgb * (.079f * expf(-a * 172.f));
  }
  if (pass >= 2 && m.role == 3)
    return V{2.41f, 1.31f, .55f};
  V n = s.n;
  float occ = .09f + .91f * sq(s.ao);
  if (pass >= 2 && m.role == 1)
    occ = .25f + .85f * s.ao;
  float amb = (.69f + .31f * n.z) * occ;
  V illumination = (l.fill * amb + (l.indoor ? V{.09f, .061f, .044f} : V{.20f, .15f, .103f}) *
                                       (1.f - sat(n.z)) * (.18f + .82f * s.ao));
  if (pass >= 2)
    illumination = illumination + V{.34f, .39f, .53f} * (s.sky * occ);
  V spec = {};
  for (int i = 0; i < 2; i++) {
    if (i && l.power == 0)
      continue;
    V D = i ? l.lamp - s.p : l.sun;
    float dis = length(D);
    V d = D / dis;
    float nl = sat(dot(d, n));
    if (nl <= 0)
      continue;
    V a = unit(cross(d, abs(d.z) < .7f ? V{0, 0, 1} : V{1, 0, 0})), b = cross(d, a);
    float lit = 0;
    for (int k = 0; k < ns; k++) {
      float ph = k * 2.4f, r = (i ? .28f / dis : .014f) * sqrtf(k * 1.f / ns);
      if (clearpath(s.p, d + (a * cosf(ph) + b * sinf(ph)) * r, i ? dis - .016f : 310.f))
        lit += 1.f / ns;
    }
    V energy = (i ? l.col * (l.power / (1.2f + dis * dis)) : l.rgb) * lit;
    illumination = illumination + energy * nl;
    float gloss = 1.f - m.rough;
    spec = spec + energy * powf(sat(dot(n, unit(d - s.d))), 8 + 100 * gloss) * nl *
                      (.016f + .27f * sq(gloss) + .23f * m.metal);
  }
  // Light returned by the pavement, the sky along an arcade, and the lit side of a room.
  if (pass >= 3) {
    float side = max(0.f, dot(n, unit(V{.77f, -.41f, .59f})));
    float foot = sat(s.p.z / .34f);
    if (m.role == 1) {
      V bounce = place >= 18 ? V{.096f, .12f, .155f} : V{.198f, .149f, .104f};
      illumination = illumination + bounce * (s.ao * (.47f + side) * (.45f + .55f * foot));
    }
    if (l.indoor) {
      float across = expf(-.138f * abs(s.p.x + 1.5f));
      illumination = illumination * mix(V{.79f, .74f, .68f}, WHITE, across);
      illumination = illumination + V{.12f, .144f, .18f} * (side * across * occ);
    } else {
      illumination = illumination * mix(V{.85f, .84f, .87f}, WHITE, sat(s.sky * 1.9f));
    }
    if (place == 10 && m.role == 0 && s.dist < 24.f) {
      float g = grain(s.p.x * 47.4f, s.p.y * 39.f);
      float a = grain(s.p.x * 14.8f, s.p.y * 16.2f);
      s.c = s.c * (.68f + .46f * g + .21f * a);
    }
  }
  V c = illumination * s.c + spec;
  if (pass >= 2) {
    float f = sq(1.f - abs(dot(n, s.d)));
    c = c + l.fill * (s.ao * f * (m.role ? .033f : .014f));
  }
  float air = l.indoor ? .001f : (pass >= 2 ? .00154f : .0055f);
  if (place == 10) {
    float f = 1 - expf(-.00041f * max(s.dist - 4.0f, 0.f));
    return mix(c, V{.68f, .554f, .398f}, f);
  }
  return mix(c, V{.68f, .73f, .77f}, 1 - expf(-max(0.f, s.dist - 4) * air));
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
