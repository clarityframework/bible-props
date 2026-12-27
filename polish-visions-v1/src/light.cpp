// Painterly CPU ray casting of animated metric scenes. No source images.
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
V cross(V a, V b) {
  return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}
float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
float length(V a) { return sqrtf(dot(a, a)); }
V unit(V a) { return a / max(1.e-12f, length(a)); }
V mix(V a, V b, float t) { return a + (b - a) * t; }
float sat(float x) { return clamp(x, 0.f, 1.f); }
float sq(float x) { return x * x; }
float fract(float x) { return x - floorf(x); }
constexpr V WHITE = {1, 1, 1};
#include <array>
struct Vertex {
  V p, n, c;
};
struct Face {
  int i, j, k;
};
struct Motion {
  V delta;
  float angle, scale;
};
struct Body {
  int kind, count;
  Vertex *v;
  Face *f;
  V *positions;
  RTCGeometry mesh;
  bool ghost, figure, rosettes;
  float co, si;
};
struct Light {
  V p, c;
  float power;
};
struct Sample {
  V p, n, c;
  float r;
  int k, id;
  V local;
};
struct Lens {
  V eye, look;
  float fov;
};
RTCDevice cpu;
RTCScene scene;
vector<Body> set;
vector<Light> points;
float second, amount;
int world;
const V ochre = {1.f, .602f, .197f}, ivory = {1.f, .803f, .474f};
float ease(float x) {
  x = sat(x);
  return x * x * (3 - 2 * x);
}
unsigned hash32(unsigned x) {
  x ^= x >> 16;
  x *= 0x7feb352dU;
  x ^= x >> 15;
  x *= 0x846ca68bU;
  x ^= x >> 16;
  return x;
}
float rand01(int i) { return (hash32(i) & 0xffffff) / 16777216.f; }
float lattice[256][256];
float field(float x, float y) {
  int i = floorf(x), j = floorf(y);
  float a = ease(x - i), b = ease(y - j);
  float *p = lattice[j & 255], *q = lattice[(j + 1) & 255];
  int u = i & 255, v = (i + 1) & 255;
  return (p[u] * (1 - a) + a * p[v]) * (1 - b) +
         ((1 - a) * q[u] + a * q[v]) * b;
}
float fBm(float x, float y) {
  float v = 0;
  for (int i = 0; i < 5; i++) {
    v += field(x, y) * (.5f / (1 << i));
    float a = x * 1.62f - y * 1.263f;
    y = 1.263f * x + 1.62f * y + 13.34f;
    x = a;
  }
  return v;
}
extern "C" void reset(int which) {
  if (!cpu) {
    cpu = rtcNewDevice("threads=4");
    for (int i = 0; i < 256; i++)
      for (int j = 0; j < 256; j++)
        lattice[i][j] = rand01(i * 256 + j);
  }
  world = which;
  if (scene)
    rtcReleaseScene(scene);
  for (auto &a : set)
    rtcReleaseGeometry(a.mesh);
  set.clear();
  scene = rtcNewScene(cpu);
  rtcSetSceneFlags(scene, RTC_SCENE_FLAG_DYNAMIC);
  rtcSetSceneBuildQuality(scene, RTC_BUILD_QUALITY_LOW);
}
extern "C" void object(int kind, int nv, Vertex *v, int nf, Face *f,
                       int ghost) {
  auto g = rtcNewGeometry(cpu, RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetGeometryBuildQuality(g, RTC_BUILD_QUALITY_REFIT);
  V *pos = (V *)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0,
                                        RTC_FORMAT_FLOAT3, sizeof(V), nv);
  rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, f,
                             0, sizeof(Face), nf);
  rtcSetGeometryMask(g, kind == 18 ? 16
                        : (kind == 20 || kind == 21 || kind == 27)
                            ? 8
                            : ((ghost & 1)
                                   ? 4
                                   : (kind == 14 || kind == 6 || kind == 18 ||
                                              kind == 25 || kind == 26
                                          ? 2
                                          : 1)));
  rtcAttachGeometry(scene, g);
  set.push_back({kind, nv, v, f, pos, g, bool(ghost & 1), bool(ghost & 2),
                 bool(ghost & 4), 1, 0});
}
extern "C" void update(int all, Motion *transforms, float t, float a, int n,
                       Light *ls) {
  second = t;
  amount = a;
  points.assign(ls, ls + n);
  for (int i = 0; i < (int)set.size(); i++) {
    Motion m = transforms[i];
    auto &obj = set[i];
    if (!all && obj.kind != 17 && obj.kind != 18 && obj.kind != 25 &&
        m.scale < 0)
      continue;
    float c = cosf(m.angle), s = sinf(m.angle);
    obj.co = c;
    obj.si = s;
    for (int j = 0; j < obj.count; j++) {
      V v = obj.v[j].p;
      V p = m.delta +
            V{c * v.x - s * v.y, s * v.x + c * v.y, v.z} * fabsf(m.scale);
      obj.positions[j] = p;
    }
    rtcUpdateGeometryBuffer(obj.mesh, RTC_BUFFER_TYPE_VERTEX, 0);
    rtcCommitGeometry(obj.mesh);
  }
  rtcCommitScene(scene);
}
bool visible(V p, V d, float limit) {
  RTCRay ray = {p.x, p.y, p.z, .0031f, d.x, d.y, d.z, 0, limit, 1, 0, 0};
  rtcOccluded1(scene, &ray);
  return ray.tfar > 0;
}
Sample trace(V o, V d, int mask = 23) {
  RTCRayHit r = {};
  r.ray = {o.x, o.y, o.z, .0018f, d.x, d.y, d.z, 0, 2000, (unsigned)mask, 0, 0};
  r.hit.geomID = RTC_INVALID_GEOMETRY_ID;
  rtcIntersect1(scene, &r);
  auto i = r.hit.geomID;
  float range = r.ray.tfar;
  Sample out = {o + d * range, {}, {}, range, -1, -1};
  if (i == RTC_INVALID_GEOMETRY_ID)
    return out;
  auto &b = set[i];
  Face f = b.f[r.hit.primID];
  float u = r.hit.u, v = r.hit.v, w = 1 - u - v;
  Vertex A = b.v[f.i], B = b.v[f.j], C = b.v[f.k];
  out.c = A.c * w + B.c * u + C.c * v;
  if (world == 2 && b.figure)
    out.local = A.p * w + B.p * u + C.p * v;
  V normal = A.n * w + B.n * u + C.n * v;
  out.n = unit({b.co * normal.x - b.si * normal.y,
                b.si * normal.x + b.co * normal.y, normal.z});
  if (dot(out.n, d) > 0)
    out.n = out.n * (-1);
  out.k = b.kind;
  out.id = i;
  return out;
}
extern "C" int probe(V *o, V *d, float *distance) {
  auto p = trace(*o, unit(*d), 31);
  *distance = p.r;
  return p.id;
}
extern "C" int solid_probe(V *o, V *d, float *distance) {
  auto p = trace(*o, unit(*d), 23);
  *distance = p.r;
  return p.id;
}
float mix(float a, float b, float w) { return a + (b - a) * w; }
#include "cloud.hpp"
V sun;
float curtain, firelight, iris;
const V amber = {1, .488f, .126f}, ice = {.247f, .531f, .707f};
const V horizon[] = {{.627f, .68f, .868f},  {.281f, .417f, .492f},
                     {.281f, .083f, .039f}, {.771f, .993f, .965f},
                     {.891f, .659f, .503f}, {.788f, .456f, .201f}};
const V zenith[] = {{.058f, .141f, .294f}, {.021f, .042f, .091f},
                    {.043f, .024f, .037f}, {.041f, .178f, .211f},
                    {.063f, .108f, .153f}, {.073f, .069f, .176f}};
float bell(float r) { return expf(-r * r); }
V dome(V d) {
  float h = d.z, f = dot(sun, d);
  V glow = world == 1 ? V{.711f, .87f, 1} : ivory;
  return mix(horizon[world], zenith[world], ramp(.034f, .624f, h)) +
         glow * (.38f * powf(sat(f), 8) + 1.494f * powf(sat(f), 114) +
                 12 * powf(sat(f), 4760));
}
V firmament(V d) {
  const bool storm = world == 1 || world == 2;
  float w = d.x / fmaxf(.21f, d.y);
  float h = d.z / fmaxf(.21f, d.y);
  V c = dome(d);
  float height = world == 0   ? .262f
                 : world == 3 ? .236f
                 : world == 5 ? .249f
                 : world == 1 ? .194f
                              : .063f;
  float radius = hypotf(w, h - height);
  if (world == 0 || world == 5 || world == 3)
    c = c +
        ivory * (2.114f * bell(radius * 3.71f) + 3.4f * bell(radius * 7.44f));
  CloudDeck deck = {CloudNoise{(unsigned)(5567 + world * 813)}, storm ? 4 : 2,
                    storm ? .821f : .846f, 1.32f, 2.0f};
  V col = {};
  float clear = 1;
  V sunward = {sun.x, sun.z, sun.y};
  V dir = {d.x, d.z, d.y};
  // A true volume sampled at the intersection with two inclined cloud layers.
  V p0 = {w * 4.1f + world * 1.2f, 1, h * 4.1f + .932f};
  int n = amount < 2 ? 10 : 21;
  V lit = world == 1   ? V{.674f, .803f, .968f}
          : world == 2 ? amber
          : world == 5 ? V{1, .614f, .252f}
                       : ivory;
  V low = zenith[world] * .43f;
  float border =
      (world == 0 || world == 3 || world == 5) ? ramp(.081f, .352f, radius) : 1;
  for (int i = 0; i < n && clear > .012f; i++) {
    float a = (i + .43f) / float(n);
    V p = p0 + V{d.x * .921f, .692f, d.z * 1.01f} * a;
    p.z += .142f * deck.field.n(p.x * 1.32f, p.z * .76f);
    float rho = deck.cloud(p, 2) * border;
    if (rho < .004f)
      continue;
    float deep = deck.cloud(p + sunward * .047f, 1) * .342f +
                 deck.cloud(p + sunward * .134f, 1) * .372f +
                 deck.cloud(p + sunward * .302f, 0) * .288f;
    float sl = expf(-deep * 4.66f);
    float mass = 1 - expf(-rho * (storm ? 16.f : 12.53f) / n);
    float silver = (storm ? .41f : .979f) + 1.54f * powf(sat(dot(d, sun)), 18);
    V shine = lit * ((.043f + sl * silver) * (.42f + .72f * a)) +
              low * (.827f + .8f * a);
    col = col + shine * (mass * clear);
    clear *= 1 - mass;
  }
  c = col + c * clear;
  if (world == 4)
    c = mix(dome(d), c, .336f);
  if (world == 1)
    c = c * V{.533f, .652f, .712f};
  if (world == 2)
    c = c * .247f;
  if (world == 5)
    c = c * (.43f + .67f * bell(radius * 3));
  return c;
}
V skyTint(V d) {
  V c = dome(d);
  if (world == 1)
    c = c * .383f;
  if (world == 2)
    c = c * .13f;
  return c;
}
V shade(Sample h, V d, bool bounce) {
  if (h.id < 0)
    return skyTint(d);
  V p = h.p, n = h.n, c = h.c;
  int k = h.k;
  V v = d * (-1);
  if (k == 14)
    return ivory * (world == 5   ? 2.81f
                    : world == 2 ? .021f + iris * 3.012f
                                 : 4.17f);
  if (k == 6 || k == 18) {
    float gas = fBm(4.1f * p.x + second * .716f, 3.83f * p.z - second * .893f);
    float body = ramp(.197f, 1.119f, gas + .44f * c.x);
    return V{1, .042f + .419f * body, .006f + .041f * body} *
           ((.198f + 3.414f * body) * (world == 2 ? firelight : 1));
  }
  if (k == 21)
    return world == 3 ? V{.021f, .271f, .177f} : V{1, .437f, .129f} * 1.257f;
  if (k == 12)
    return amber * 1.14f;
  if (k == 22 || k == 23 || k == 24) {
    c = (k == 22   ? V{.906f, .771f, .393f}
         : k == 23 ? V{.039f, .246f, .181f}
                   : V{.009f, .004f, .003f}) *
        (.041f + .959f * iris);
  }
  float r = h.r;
  float x = p.x + .391f * p.y, y = p.y + .762f * p.z, z = p.z + .241f * p.x;
  float dust = fBm(x * .79f + z, 1.19f * y + .64f * z);
  float salt = field(86.f * (x + .61f * y), 113.f * z + 54.f * y);
  float ridges = fBm(x * 4.26f, 4.63f * y + z * 2.826f);
  float fall = 1;
  if (k == 2 || k == 1 || k == 0) {
    c = c * (.336f + .691f * dust + .41f * salt + .312f * ridges);
    n = unit(n + V{field(13 * x, 12 * y) - .5f, salt - .5f, dust - .5f} *
                     (k == 2 ? .26f : .137f));
  }
  if (world == 4 && k == 2) {
    float crust = fBm(x * 3.44f, y * 4.612f);
    c = c * (.681f + .693f * crust);
    c = c * (.891f + .18f * sin(53 * z + 2.616f * salt));
  }
  if (world == 4 && (k == 1 || k == 2)) {
    float line = field(x * .37f + y * .24f, p.z * 6.6f + .58f * dust);
    c = c * (.47f + .561f * ridges + .467f * line);
    if (k == 1)
      c = c * (.47f + .691f * ramp(.014f, .223f, line));
  }
  if (k == 13)
    c = c * (.91f + .203f * salt);
  float dotv = sat(dot(v, n));
  float rim = 1 - dotv;
  V ambient = world == 2   ? V{.076f, .034f, .025f}
              : world == 1 ? V{.111f, .192f, .252f}
                           : V{.262f, .291f, .374f};
  V sunColor = world == 1   ? V{.39f, .61f, .819f}
               : world == 2 ? V{1, .219f, .056f} * .314f
               : world == 4 ? V{2.149f, 1.436f, .764f}
                            : ivory * 1.236f;
  V normal = p + n * .004f;
  bool metal = k == 8 || k == 11;
  V reflected = d - n * (2 * dot(n, d));
  if ((k == 17 || k == 15) && !bounce) {
    float A = fBm(4.67f * x + 6.7f * y, 7.7f * z + 5.063f * y);
    float B = field(18.f * y, 24.f * x);
    float b = k == 17 ? .556f : .0029f;
    n = unit(n + V{(A - .47f) * b, (B - .5f) * b * .711f, 0});
    if (dot(n, d) > 0)
      n = n * (-1);
    reflected = d - n * (2 * dot(n, d));
    auto back = trace(p + n * .017f, reflected);
    V rgb = shade(back, reflected, true);
    if (k == 15) {
      if (back.k == 6 || back.k == 14)
        rgb = rgb * 3.271f;
      float interference = field(12.67f * x + 3.719f, 28.6f * y + 3.749f * A);
      rgb = rgb + ice * (.074f * ridges + .218f * powf(interference, 12.f));
      float caustic = powf(sat((A * .783f + B * .217f) * 1.132f), 8.f);
      return mix(V{.018f, .116f, .139f} + ice * (.12f * A + .461f * caustic),
                 rgb * V{.186f, .414f, .592f}, .684f + .262f * rim * rim);
    }
    float foam = ramp(.53f, 1.296f, p.z + A * .471f) *
                 ramp(.19f, .817f, ridges * .71f + B * .43f);
    return mix(mix(V{.013f, .061f, .086f}, rgb, .19f + .657f * sq(rim)),
               V{.639f, .793f, .836f}, foam * .91f);
  }
  V illum = ambient * (.624f + .535f * n.z);
  V spec = {};
  if (visible(normal, sun, 1000)) {
    illum = illum + sunColor * sat(dot(n, sun));
    spec = spec + sunColor * (powf(sat(dot(reflected, sun)), metal ? 39 : 13) *
                              (metal ? 2.414f : .042f));
  }
  for (auto lamp : points) {
    V diff = lamp.p - p;
    float r2 = dot(diff, diff);
    V axis = unit(diff);
    float power = lamp.power / (2.43f + r2);
    if (world == 0 && lamp.p.y > 0)
      power *= .143f + .857f * curtain;
    if (world == 2)
      power *= firelight;
    if (power > .012f && visible(normal, axis, sqrtf(r2) - .014f)) {
      illum = illum + lamp.c * (power * sat(dot(n, axis)));
      spec = spec + lamp.c * (powf(sat(dot(reflected, axis)), metal ? 24 : 9) *
                              power * (metal ? 1.57f : .126f));
    }
  }
  if (!bounce && r < 41.f) {
    float occl = 0;
    const V ao[] = {{-.391f, .741f, .539f},
                    {.74f, .04f, .67f},
                    {-.74f, -.646f, .161f},
                    {.55f, -.535f, .657f}};
    for (auto u : ao)
      if (!visible(normal, unit(n + u), .617f))
        occl += .1667f;
    illum = illum * sq(1 - occl);
  }
  if (metal)
    illum = illum * .57f + skyTint(reflected) * (.211f + .363f * sq(rim));
  if (world == 4)
    illum = illum * .764f;
  V rgb = c * illum + spec;
  if (world == 2) {
    rgb = rgb * mix(.179f, 1.f, ramp(.838f, 2.7f, second));
    if (k == 22)
      rgb = rgb + ivory * (iris * .979f);
    if (k == 8 || k == 11)
      rgb = rgb + amber * (.244f * firelight * sq(1 - abs(n.y)));
    if (k == 22 || k == 23 || k == 24)
      rgb = rgb * (.263f + .844f * iris);
  }
  if (world == 5 && p.y > 235 && k != 2)
    rgb = rgb + amber * (.31f + .579f * sat(ridges));
  if (world == 1 && k == 7)
    rgb = rgb * .17f;
  return rgb;
}
V veil(Sample h, V d, V c, V o) {
  float w = d.x / max(.12f, d.y), z = d.z / max(.12f, d.y);
  float r = h.r;
  auto glow = [&](V source, float scale) {
    V a = source - o, b = unit(a);
    return bell(length(d - b) / scale) * ramp(.35f, 1.f, r / length(a));
  };
  float f = fBm(7 * w + 3.312f, 7 * z + 8.011f);
  if (world == 0) {
    float g = glow({0, 4.41f, 5.7f}, .194f);
    float u = 1.f - expf(-.0051f * min(23.f, r));
    c = mix(c, V{.43f, .561f, .731f}, u);
    float cloud = ramp(5.f, 18.f, r) * ramp(.47f, .09f, z + .174f * f) *
                  ramp(.093f, .424f, abs(w));
    c = mix(c, ivory * (.328f + .858f * f), cloud * .82f);
    c = c + ivory * (g * (.012f + curtain * .171f));
    float ray = fBm(10 * atan2f(w, .35f - z), 6.11f);
    float source = bell(4.81f * (z - .312f)) * bell(4.6f * w);
    c = c + ivory * (source * ray * curtain * .519f);
  }
  if (world == 1) {
    float fog = ramp(6.f, 38.f, r);
    V spray = V{.217f, .321f, .354f} * (.44f + .462f * f);
    float rho =
        r > 200 ? .173f : .537f * fog + .722f * ramp(.132f, -.05f, z) * fog;
    float torn = fBm(w * 9.6f + 7.6f, z * 24.5f + 4.417f);
    float mist = ramp(8, 19, r) *
                 ramp(.217f, -.019f, z + .281f * (torn - .42f)) *
                 ramp(-.24f, .02f, z);
    spray = spray * (.46f + .78f * torn);
    c = mix(c, spray, sat(rho * .638f + mist * .434f));
    float rain = field(w * 278.f - z * 54.f, z * 9.3f);
    c = c + ice * (.118f * mist * torn + .068f * powf(rain, 9));
    float foam = fBm(w * 31.f, 53.f * z + .837f * f);
    float spindrift = ramp(9.f, 24.f, r) *
                      bell((z - .015f - .034f * torn) * 18.13f) *
                      ramp(.32f, .826f, foam);
    c = mix(c, ice * .618f, .641f * spindrift);
    if (h.k == 7)
      c = c * .864f;
    if (h.k == 7)
      c = mix(c, ice * .148f, ramp(.586f, .848f, torn) * .714f);
  }
  if (world == 2) {
    c = mix(c, V{.212f, .059f, .016f} * (.47f + .432f * f),
            ramp(5.f, 33.f, r) * .52f);
    if (r < 6.24f)
      return c;
    float smoke = fBm(4.54f * w + 1.182f, 7.715f * z - .114f * second);
    float column =
        firelight * (.217f + .724f * smoke) * glow({.63f, .437f, .59f}, .239f);
    c = c + amber * (column * .679f);
    float plume = bell((z + .058f) * 12.33f) * bell(w * 2.67f);
    float hot = fBm(w * 57.6f + sin(27.f * z - second * 2.12f) * .65f,
                    z * 19.34f - .986f * second);
    c = c + V{1, .249f, .019f} *
                (plume * (.017f + .381f * ramp(.328f, .729f, hot)) * firelight);
    float front = 1 - ramp(.273f, 2.63f, second + .497f * (smoke - .532f));
    if (h.k != 18 && h.k != 6) {
      float weight = front * ramp(4.462f, 7.f, r);
      c = mix(c, V{.149f, .039f, .017f} * (.042f + .917f * smoke * smoke),
              weight);
    }
    c = c + V{1, .196f, .01f} * (.083f * bell((z + .101f) * 8.14f) * smoke);
  }
  if (world == 3) {
    c = mix(c, V{.046f, .215f, .246f}, ramp(7, 81, r) * .368f);
    if (h.k == 15) {
      float q = field(4.8f * h.p.x + .712f * h.p.y, h.p.y * 31.67f);
      float ray = fBm(w * 22, 16 * z + q * .201f);
      c = c * V{.689f, .778f, .761f} +
          ivory * (.073f * q * q + .149f * sq(ray));
    }
    float g = glow({0, 6.614f, 6.27f}, .186f);
    c = c + ivory * (g * .23f + glow({0, 6.614f, 6.27f}, .059f) * .77f);
  }
  if (world == 4) {
    if (h.id >= 0)
      c = mix(c, V{.756f, .574f, .417f}, 1 - expf(-r * .0083f));
  } else if (world == 5) {
    float v = glow({0, 342, 121}, .239f);
    float bank = ramp(91, 277, r) * ramp(.217f, .089f, z + .196f * (f - .551f));
    c = mix(c, V{.452f, .337f, .341f} * (.676f + .927f * f),
            ramp(9, 277, r) * .341f);
    c = mix(c, ivory * (.319f + .947f * f), bank);
    float plume = fBm(28.f * w + z * 2.122f, 2.f * z);
    float down = bell((z - .13f) * 4.77f) * ramp(59.f, 188.f, r) *
                 (1 - ramp(.167f, .361f, abs(w)));
    float shaft = fBm(45.32f * w + 11.32f * z, z * 4.219f);
    c = c + V{1, .618f, .243f} *
                (v * .311f + down * (.318f * plume + .35f * shaft));
    if (h.k == 2)
      c = c * V{.427f, .546f, .788f};
  }
  return c;
}
float tint(float x) {
  return sat((x * (2.11f * x + .054f)) / (x * (2.062f * x + .741f) + .223f));
}
extern "C" void paint(int W, int H, int aa, Lens *cam, float gain, V *light,
                      unsigned char *pixels) {
  sun = *light;
  curtain = ramp(.29f, 4.54f, second);
  firelight = .378f + .946f * ramp(.312f, 1.964f, second) -
              .235f * ramp(2.761f, 4.804f, second);
  iris = ramp(2.473f, 4.26f, second);
  V o = cam->eye, d = unit(cam->look - o), right = unit(cross(d, {0, 0, 1})),
    up = cross(right, d);
  float step = 2 * tanf(cam->fov * .0087266463f) / W;
  static vector<V> skies;
  static int prior = -1, rev = 0;
  static Lens camera{};
  if (prior != world || rev != int(amount) || int(skies.size()) != W * H ||
      length(camera.eye - o) > .00001f ||
      length(camera.look - cam->look) > .00001f || camera.fov != cam->fov) {
    skies.assign(W * H, V{-1, 0, 0});
    prior = world;
    rev = int(amount);
    camera = *cam;
  }
#pragma omp parallel for schedule(dynamic, 4)
  for (int j = 0; j < H; j++)
    for (int i = 0; i < W; i++) {
      V col = {};
      int idx = j * W + i;
      for (int s = 0; s < aa; s++) {
        float u = (s + .5f) / aa,
              v = fract(.5f + .618034f * (s - .5f * (aa - 1)));
        V ray = unit(d + right * ((i + u - W * .5f) * step) +
                     up * ((H * .5f - j - v) * step));
        auto h = trace(o, ray, 31);
        V rgb;
        if (h.id < 0) {
          auto &back = skies[idx];
          if (back.x < 0)
            back = firmament(unit(d + right * ((i + .5f - W * .5f) * step) +
                                  up * ((H * .5f - j - .5f) * step)));
          rgb = back;
        } else
          rgb = shade(h, ray, false);
        col = col + veil(h, ray, rgb, o);
      }
      float x = float(i) / W, y = float(j) / H;
      float grain = .036f * (rand01(idx) - .5f);
      float vig = sat(1.065f - .966f * sq(x - .5f) - .644f * sq(y - .488f));
      col = col * ((gain / aa) * vig * (1 + grain));
      for (int k = 0; k < 3; k++) {
        float a = tint((&col.x)[k]);
        pixels[idx * 3 + k] =
            (unsigned char)(.5f +
                            255 * sat(powf(a, .4545f) + grain * .23f + .009f));
      }
    }
}
