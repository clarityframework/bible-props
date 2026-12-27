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
struct Vert {
  V p, n, c;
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
extern "C" void geometry(int nv, int nf, int kind, Vert *v, Tri *f) {
  auto g = rtcNewGeometry(device, RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, v, 0, sizeof(Vert), nv);
  rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, f, 0, sizeof(Tri), nf);
  if (kind == 8)
    rtcSetGeometryMask(g, 2);
  rtcCommitGeometry(g);
  rtcAttachGeometry(scene, g);
  rtcReleaseGeometry(g);
  objects.push_back({v, f, kind});
}
extern "C" void commit() { rtcCommitScene(scene); }
bool clearpath(V p, V d, float t = 350) {
  RTCRay ray = {p.x, p.y, p.z, .00086f, d.x, d.y, d.z, 0, t, 1U, 0, 0};
  rtcOccluded1(scene, &ray);
  return ray.tfar >= 0;
}
struct Lamp {
  V p, c;
  float power;
};
struct Env {
  V eye, x, y, b, ambient, sun;
  float lens, power, haze;
  int count, round, index;
};
Env env;
Lamp *lights;
unsigned hash1(unsigned x) {
  x = (x ^ (x >> 16)) * 0x7feb352d;
  x = (x ^ (x >> 15)) * 0x846ca68b;
  return x ^ (x >> 16);
}
float rng(unsigned x) { return (hash1(x) >> 8) * 0x1p-24f; }
float lerp(float a, float b, float v) { return a + (b - a) * v; }
float smooth(float x) { return x * x * (3 - 2 * x); }
float noise(float x, float y) {
  unsigned k = unsigned(int(floorf(x))) + unsigned(int(floorf(y))) * 52133u;
  x = smooth(fract(x));
  y = smooth(fract(y));
  return lerp(lerp(rng(k), rng(k + 1), x), lerp(rng(k + 52133), rng(k + 52134), x), y) - .5f;
}
struct Hit {
  V p, n, c;
  float d;
  int k;
};
Hit trace(V p, V d) {
  RTCRayHit r = {};
  r.ray = {p.x, p.y, p.z, .0004f, d.x, d.y, d.z, 0, 130, ~0U, 0, 0};
  r.hit.geomID = RTC_INVALID_GEOMETRY_ID;
  rtcIntersect1(scene, &r);
  auto &h = r.hit;
  if (h.geomID == RTC_INVALID_GEOMETRY_ID)
    return {{}, {}, {}, 130, -1};
  auto g = objects[h.geomID];
  auto f = g.f[h.primID];
  Vert a = g.v[f.i], b = g.v[f.j], c = g.v[f.k];
  float u = h.u, v = h.v, w = 1 - u - v, t = r.ray.tfar;
  V n = unit(a.n * w + b.n * u + c.n * v);
  if (dot(n, d) > 0)
    n = n * (-1.f);
  return {p + d * t, n, a.c * w + b.c * u + c.c * v, t, g.kind};
}
V perturb(Hit &h) {
  auto [p, n, c, dist, k] = h;
  float x = p.x + p.y * .617f, y = p.z + p.y * .277f - p.x * .08f;
  if (fabsf(n.z) > .8f)
    x = p.x, y = p.y;
  float a = noise(5 * x, 5 * y), b = noise(33 * x, 31 * y), q = noise(258 * x, 265 * y);
  float gain = 1.f + .075f * a + .064f * b + .066f * q;
  if (k == 1)
    gain += .126f * noise(x * 237, y * 13) + .052f * sinf(x * 374 + 21 * a + 4 * b);
  if (k == 3)
    gain += .061f * noise(x * 305, y * 89);
  if (k == 11 || k == 0 || k == 2 || k == 12)
    gain += .069f * b + .063f * a + .124f * q;
  if (k == 9)
    h.n = unit(n + V{.044f * sinf(y * 135 + x * 56), .021f * cosf(x * 74 + y * 15), 0});
  if (env.round >= 2 && (k == 0 || k == 11)) {
    gain += .23f * noise(x * 95, y * 131) + .31f * noise(7 * x, 18 * y) + .17f * q;
    h.n = unit(n + V{.15f * q, .095f * b, .137f * noise(x * 73, y * 92)});
  }
  if (env.round >= 3) {
    float f = noise(x * 1.615f + y * .16f, y * 1.914f);
    if (k == 10) {
      float line = fabsf(sinf(16.f * (x * .63f + y * .368f + .286f * f + .107f * a + .042f * b)));
      gain += .104f * f + .059f * b - .092f * sat(1 - line * 7);
      if (fabsf(n.z) > .985f && p.z < .001f) {
        float u = fract(p.x / 1.123f), v = fract((p.y - .37f) / .849f);
        float edge = min(min(u, 1 - u), min(v, 1 - v));
        gain = (gain + .056f * noise(floorf(p.x / 1.123f), floorf((p.y - .37f) / .849f))) *
               (1 - .46f * sat(1 - edge * 139));
      }
    }
    if (k == 2 || k == 11 || k == 0) {
      gain += .169f * f + .066f * noise(1 + x * 78, 4 + y * 61);
      gain *= 1 - .177f * sat(7 * (b + .53f * a + .34f * q - .37f));
      if (k == 2 && p.z < .93f)
        gain *= 1 - .22f * sat(1 - p.z + .38f * a);
    }
    if (k == 3)
      gain += .11f * noise(381 * x, 179 * y) + .049f * sinf(906 * x + 2.f * sinf(53 * y));
    if (k == 5)
      gain += .16f * sinf(x * 431 + y * 61 + 13 * a) + .168f * b;
    if (k == 1 || k == 6)
      gain += .19f * b + .115f * q;
    if (k == 4)
      gain += .065f * q + .038f * b;
    if (k == 9)
      h.n = unit(n + V{.011f * sinf(y * 65 + x * 22), .006f * cosf(x * 23 + y * 5), 0});
  }
  if (env.round >= 4) {
    if (k == 5)
      gain += .146f * noise(x * 207, y * 163) + .25f * q - .16f * sinf(x * 431 + y * 61 + 13 * a);
    if (k == 1) {
      float z = x + .014f * noise(x * 5, y * 4) + .011f * noise(x * 14, y * .415f);
      gain += .16f * noise(z * 163, y * 3.21f) + .066f * sinf(z * 600);
    }
    if (k == 10 && env.index == 6 && p.z < .088f)
      gain += .23f * noise(floorf(p.x / 1.123f), floorf((p.y - .37f) / .849f));
  }
  return c * c * (gain * gain);
}
V shade(V d, unsigned seed, int samples) {
  Hit a = trace(env.eye, d);
  if (a.k < 0)
    return env.index == 6 ? V{3.22f, 2.74f, 1.97f} : V{.053f, .067f, .114f};
  if (a.k == 8)
    return V{10, 3.21, .421};
  V color = perturb(a);
  V p = a.p, n = a.n;
  V org = p + n * .0011f;
  float occ = 0;
  float phase = rng(seed) * 6.283185f, off = rng(seed + 71);
  V b = unit(cross(n, fabsf(n.z) < .9f ? V{0, 0, 1} : V{1, 0, 0})), c = cross(b, n);
  for (int i = 0; i < samples; i++) {
    float z = (i + off) / samples, f = phase + i * 2.3999632f;
    V q = (b * cosf(f) + c * sinf(f)) * sqrtf(z) + n * sqrtf(1 - z);
    occ += clearpath(org, q, .12f + .82f * sq(fract(i * .6943f + off)));
  }
  float ao = .26f + .74f * occ / samples;
  float key = sat(dot(n, unit(V{-.53f, -.56f, .71f})));
  V ambient = env.ambient * (ao * (.57f + .58f * key + .174f * n.z));
  V direct = {};
  float spec = (a.k == 7    ? .645f
                : a.k == 6  ? .181f
                : a.k == 10 ? .103f
                : a.k == 9  ? .93f
                : a.k == 4  ? .058f
                            : .014f);
  float exponent = (a.k == 7 || a.k == 9) ? 72.f : 26.f;
  for (int i = 0; i < env.count; i++) {
    auto l = lights[i];
    V dir = l.p - p;
    float len = length(dir);
    dir = dir / max(len, .0001f);
    float nl = dot(dir, n);
    float w = l.power / (.138f + sq(len));
    if (nl > 0 && clearpath(org, dir, max(.001f, len - .013f))) {
      float shine = spec * powf(sat(dot(n, unit(dir - d))), exponent);
      direct = direct + l.c * (color * nl + WHITE * shine) * w;
    }
    ambient = ambient + l.c * (.088f * ao * w);
  }
  if (env.power > 0) {
    float k = dot(env.sun, n);
    if (k > 0 && clearpath(org, env.sun)) {
      float h = powf(sat(dot(n, unit(env.sun - d))), exponent);
      direct = direct + V{1, .731f, .431f} * (color * k + WHITE * (spec * h)) * env.power;
    }
  }
  V result = ambient * color + direct;
  if (env.round >= 2 && a.k == 9) {
    Hit q = trace(org, d - n * (2 * dot(n, d)));
    result = mix(result, q.k >= 0 ? q.c * q.c * .72f : WHITE * .54f, .47f);
  }
  if (env.haze > 0)
    result = mix(result, V{.534f, .473f, .386f}, 1 - expf(-env.haze * a.d));
  if (env.round >= 3) {
    if (a.k == 3 || a.k == 4 || a.k == 5) {
      float rim = powf(sat(1 + dot(n, d)), 3.f);
      result =
          result + (env.ambient + V{.09f, .06f, .025f}) * (ao * rim * (env.round >= 4 ? .171f : .452f));
    }
    if (env.index == 6 && a.p.x < 4.9f) {
      float sum = 0;
      for (int i = 0; i < 36; i++) {
        V point = env.eye + d * ((i + off) * a.d / 36.f);
        float t = (4.904f - point.x) / env.sun.x;
        V q = point + env.sun * t;
        float dx = fabsf(fract(q.y / 3.2f) - .5f) * 3.2f;
        float w = sat((.799f - dx) * 8.f) * sat((q.z - 7.368f) * 6.f) * sat((10.01f - q.z) * 6.f) *
                  sat((16.f - fabsf(q.y)) * 4.f);
        sum += w * sat(4.86f - fabsf(point.x));
      }
      result = result + V{1, .735f, .4f} * (sum * a.d * (env.round >= 4 ? .000397f : .000934f));
    }
    if (env.index <= 3)
      result = result * V{1, .946f, .907f} + V{.001f, .004f, .008f};
  }
  return result;
}
unsigned char film(float s) {
  s = max(0.f, s);
  float t = s * (2.23f * s + .158f) / (s * (2.19f * s + .875f) + .21f);
  return (unsigned char)(sqrtf(sat(t)) * 255 + .5f);
}
extern "C" void draw(int W, int H, int N, int samples, Env *e, Lamp *L, unsigned char *out) {
  env = *e;
  lights = L;
#pragma omp parallel for schedule(dynamic, 4)
  for (int y = 0; y < H; y++)
    for (int x = 0; x < W; x++) {
      int j = x + y * W;
      V col = {};
      for (int l = 0; l < N; l++) {
        float u = (x + (l + .5f) / N) / W - .5f, v = (.5f * H - y - fract(.5f / N + .618034f * l)) / W;
        V dir = unit((env.x * u + env.y * v) * 36.f - env.b * env.lens);
        col = col + shade(dir, hash1(j + l * W * H), samples);
      }
      col = col * ((1 - .903f * (sq(x * 1.f / W - .5f) + sq((y - .5f * H) / W))) / N);
      out[3 * j] = film(col.x);
      out[3 * j + 1] = film(col.y);
      out[3 * j + 2] = film(col.z);
    }
}
