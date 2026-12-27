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
// Embree primary, solar and ambient visibility. Coordinates in metres.
RTCDevice cpu;
RTCScene scene;
struct Obj {
  int k;
  Vertex *v;
  Face *f;
};
vector<Obj> objects;
extern "C" void begin(int id) {
  if (!cpu) {
    cpu = rtcNewDevice("threads=4");
    for (int i = 0; i < 256; i++)
      for (int j = 0; j < 256; j++)
        lattice[i][j] = rand01(256 * i + j);
  }
  world = id;
  if (scene)
    rtcReleaseScene(scene);
  scene = rtcNewScene(cpu);
  rtcSetSceneFlags(scene, RTC_SCENE_FLAG_DYNAMIC);
  objects.clear();
}
extern "C" void add(int k, int nv, Vertex *v, int nf, Face *f) {
  auto mesh = rtcNewGeometry(cpu, RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetSharedGeometryBuffer(mesh, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3,
                             v, 0, sizeof(Vertex), nv);
  rtcSetSharedGeometryBuffer(mesh, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3,
                             f, 0, sizeof(Face), nf);

  rtcCommitGeometry(mesh);
  rtcAttachGeometry(scene, mesh);
  rtcReleaseGeometry(mesh);
  objects.push_back({k, v, f});
}
extern "C" void ready() { rtcCommitScene(scene); }
RTCRay ray(V p, V d, float far = 1e6f) {
  return {p.x, p.y, p.z, .0006f, d.x, d.y, d.z, 0, far, ~0u, 0, 0};
}
bool block(V p, V d, float far) {
  auto r = ray(p, d, far);
  r.mask = 1;
  rtcOccluded1(scene, &r);
  return r.tfar < 0;
}
V sun;
float strength, rough, haze, level, skyweight;
V amber, aircolor, hot, high, lamp, foot;
float flame, radius, roof;
V transmittance(V c, V o, V d, float limit) {
  if (flame > 0) {
    V v = lamp - o;
    float a = dot(v, d);
    if (a > 0 && a < limit + .071f) {
      float k = dot(v - d * a, v - d * a);
      c = c + V{1, .314, .052} * (.0018f * flame / (k + .0014f));
    }
  }
  if (radius <= 0)
    return c;
  V m = o - foot;
  V w = m - sun * dot(m, sun), t = d - sun * dot(d, sun);
  float A = dot(t, t), B = dot(w, t), C = dot(w, w) - radius * radius;
  float v = B * B - A * C;
  if (v <= 0 || A < 1.e-7f)
    return c;
  float a = max(.0f, (-B - sqrtf(v)) / A), b = min(limit, (-B + sqrtf(v)) / A);
  if (abs(d.z) > .00001f) {
    float low = (0 - o.z) / d.z, hi = (roof - o.z) / d.z;
    a = max(a, min(low, hi));
    b = min(b, max(low, hi));
  }
  if (a > b)
    return c;
  float dense = 1 - expf(-.31f * (b - a));
  return c + amber * (dense * .68f);
}
V air(V d) {
  float sunray = sat(dot(d, sun));
  float t = sat(d.z);
  float amp = fBm(d.x * 4.6f + 5 * d.z, 6 * d.y + 4 * d.z);
  float cum = fBm(6 * d.x + 1.5f * amp, 15 * d.z + 4 * d.y + 2 * amp);
  float ripple = field(11 * d.x + 5 * cum, 38 * d.z + 3 * amp);
  float cover =
      ease(1.93f * (cum * .7f + .43f * amp + .14f * ripple + skyweight - .6f));
  V sky = mix(hot, high, sat(sqrtf(t) * 1.34f));
  V c = mix(sky, sky * V{.46f, .54f, .65f} * (.17f + .53f * cum),
            cover * sat(.22f + 5 * t));
  return c + amber * ((.32f * powf(sunray, 26) + 1.15f * powf(sunray, 480) +
                       7 * ease((sunray - .99994f) * 30000)) *
                      (1 - .7f * cover));
}
V shade(V o, V d, int seed, int bounce = 0) {
  RTCRayHit rh{};
  rh.ray = ray(o, d);
  rh.hit.geomID = RTC_INVALID_GEOMETRY_ID;
  rtcIntersect1(scene, &rh);
  auto hit = rh.hit;
  if (hit.geomID == RTC_INVALID_GEOMETRY_ID)
    return transmittance(air(d), o, d, 1e6f);
  float t = rh.ray.tfar;
  V p = o + d * t;
  auto q = objects[hit.geomID];
  Face f = q.f[hit.primID];
  auto a = q.v[f.i], b = q.v[f.j], c = q.v[f.k];
  float u = hit.u, v = hit.v, w = 1 - u - v;
  V n = unit(a.n * w + b.n * u + c.n * v);
  if (dot(n, d) > 0)
    n = n * -1;
  V base = a.c * w + b.c * u + c.c * v;
  float x = p.x, y = p.y, z = p.z;
  float phi = 6.283185f * rand01(seed), r = rand01(seed + 31);
  V s = {cosf(phi) * sqrtf(r), sinf(phi) * sqrtf(r), sqrtf(1 - r)};
  V h = p + n * max(.0009f, .000025f * t);

  V fog = mix(hot, aircolor, .38f);
  float fogAmount = 1 - expf(-haze * t);
  if (q.k == 1) {
    float a = fBm(1.7f * x + z, 7.f * y + .32f * x + 3 * z) - .48f;
    float b = fBm(.87f * x + y * .23f, 2.75f * y + z + a) - .48f;
    V norm = unit(n + V{a + .26f * b, b * 1.31f + .23f * a, 0} * rough);
    if (dot(norm, d) > 0)
      norm = norm * -1;
    V dir = d - norm * (2 * dot(norm, d));
    V reflected = bounce ? air(dir) : shade(p + norm * .0025f, dir, seed, 1);
    float fresnel = .085f + .81f * powf(1 - sat(-dot(d, norm)), 3.4f);
    float spec = powf(sat(dot(dir, sun)), rough < .15f ? 1300 : 460);
    float sunlight = block(h, sun, 1500) ? .21f : 1;
    float glow = powf(sat(dot(dir, sun)), 28);
    V c =
        mix(base * (.52f + .52f * sat(norm.z) + .54f * b), reflected, fresnel);
    c = c * sunlight +
        amber * (sunlight * strength * (spec * 4.05f + glow * .058f));
    if (rough > .6f) {
      float foam =
          sat((z - level + 1.56f * a - 1.39f) * 1.58f) * sat(2.5f * b + .7f);
      float breaking = fBm(x * 11 + 2.3f * a, 8 * y + 3.6f * z + b * 1.6f);
      foam = sat(foam * (.6f + breaking) +
                 sat((breaking + .28f * a - .687f) * 5.8f) * .76f);
      c = mix(c, V{.82, .82, .73} * sunlight * (.65f + .34f * s.z), foam);
    }
    return mix(c, fog, fogAmount * .68f);
  }
  V axis = unit(cross(n, abs(n.z) > .85f ? V{1, 0, 0} : V{0, 0, 1}));
  V dir = axis * s.x + cross(n, axis) * s.y + n * s.z;
  float ao = block(h, dir, .55f) ? .61f : 1.f;
  float bright = sat(dot(n, sun));
  if (bright > 0 && block(h, unit(sun + s * .004f), 3000))
    bright = 0;
  float rim = (1 + dot(n, d));
  float edge = powf(sat(dot(sun, d)), 7) * rim * rim;
  V lit = aircolor * (ao * (.46f + .41f * sat(n.z + .26f))) +
          amber * (strength * bright);
  if (q.k == 3)
    base = base * (.66f + .67f * fBm(x * 4.4f + y * 1.7f, 3 * z + y * 3.3f));
  if (q.k == 4)
    base = base * (.75f + .48f * field(x * 3 + y, 34 * z + 3 * x));
  if (q.k == 6)
    lit = lit + amber * (.33f * sq(dot(n, sun)));
  if (flame > 0) {
    V delta = lamp - h;
    float dist = length(delta);
    V l = unit(delta);
    V sampled = lamp + V{.023f * (s.x), .022f * (s.y), .069f * (s.z - .5f)};
    float ok =
        block(h, unit(sampled - h), max(.001f, length(sampled - h) - .059f))
            ? .57f
            : 1.f;
    lit = lit + V{1, .421, .127} * (ok * flame * (.09f + sat(dot(n, l))) /
                                    (.028f + dist * dist));
  }
  if (q.k == 8) {
    float angle = atan2f(y, x) * 3.81972f + ((int)floorf(z * 4) % 2) * .48f;
    if (fract(z * 4.0f) < .035f || fract(angle) < .022f)
      base = base * .39f;
    lit = lit * clamp((z + 5.5f) * .18f, .095f, 1.f);
  }
  if (q.k == 9) {
    float u = (x + .219f) / .438f;
    float line = (z - .365f) * 27 + .071f * field(u * 11, z * 18) + .06f * u;
    float row = floorf(line),
          col = u * 42.f - .13f * fract(line) + .19f * field(u * 9, row);
    float letter = floorf(col);
    float kind = field(letter, row);
    float x0 = fract(col), y0 = fract(line) * 1.67f;
    if (u > .082f && u < .632f + .293f * field(row, 2) && z > .366f &&
        z < 1.715f && y0 < 1.f && kind > .118f) {
      float pen = .061f + .068f * field(41 * u, z * 30);
      float stem = abs(x0 - .196f + .09f * y0);
      float crossbar = abs(y0 - .463f - kind * .413f);
      float bend = abs(
          sqrtf(sq((x0 - .417f) * 1.13f) + sq((y0 - .466f) * .77f)) - .308f);
      bool ink =
          kind < .284f   ? stem < pen
          : kind < .403f ? bend < pen * .72f
          : kind < .553f
              ? (stem < pen ||
                 (x0 < .73f && (crossbar < .072f || abs(y0 - .12f) < .075f)))
          : kind < .712f ? (abs(abs(x0 - .453f) - (.31f - .297f * y0)) < .074f)
          : kind < .875f ? (stem < pen || abs(x0 - .673f) < .086f ||
                            (x0 < .61f && crossbar < .08f))
                         : abs(x0 - .4f + .27f * sinf(5.3f * y0)) < .099f;
      if (ink)
        base = base * (.09f + kind * .14f);
    }
  }
  V radiance = base * lit + amber * edge * .154f;
  if (q.k == 7)
    radiance = radiance + base * 2.45f;
  return transmittance(mix(radiance, fog, sat(fogAmount * .82f)), o, d,
                       rh.ray.tfar);
}
float rgb(float x) {
  x = max(0.f, x);
  float f = (x * (2.51f * x + .03f)) / (x * (2.43f * x + .59f) + .14f);
  return powf(sat(f), .45455f);
}
extern "C" void paint(int w, int h, int spp, V *camera, int version,
                      unsigned char *out) {
  V o = camera[0], d = unit(camera[1] - o);
  V side = unit(cross(d, {0, 0, 1})), up = cross(side, d);
  sun = camera[2];
  strength = camera[3].y;
  rough = camera[3].z;
  amber = camera[4];
  aircolor = camera[5];
  hot = camera[6];
  level = camera[7].x;
  haze = camera[7].y;
  skyweight = camera[7].z;
  high = camera[8];
  lamp = camera[9];
  flame = camera[10].x;
  radius = camera[10].y;
  roof = camera[10].z;
  foot = camera[11];
  float focus = w * camera[3].x / 20.25f;
#pragma omp parallel for schedule(dynamic, 2)
  for (int y = 0; y < h; y++)
    for (int x = 0; x < w; x++) {
      V c{};
      int off = y * w + x;
      for (int k = 0; k < spp; k++) {
        float sx = (k + .5f) / spp, sy = fract(.5f + .618034f * k);
        V r = unit(d * focus + side * (x + sx - w * .5f) +
                   up * (h * .5f - y - sy));
        c = c + shade(o, r, off * 117 + k * 693);
      }
      c = c * (1.07f / spp);
      out[3 * off] = roundf(255 * rgb(c.x));
      out[3 * off + 1] = roundf(255 * rgb(c.y));
      out[3 * off + 2] = roundf(255 * rgb(c.z));
    }
}
// First surface only. Keep the sky out of the inventory of objects.
extern "C" void coverage(int w, int h, V *camera, int32_t *ids) {
  V o = camera[0], d = unit(camera[1] - o), side = unit(cross(d, {0, 0, 1})),
    up = cross(side, d);
  float focal = w * camera[3].x / 20.25f;
#pragma omp parallel for
  for (int y = 0; y < h; y++)
    for (int x = 0; x < w; x++) {
      V dir = unit(d * focal + side * (x + .5f - w * .5f) +
                   up * (h * .5f - y - .5f));
      RTCRayHit a{};
      a.ray = ray(o, dir);
      a.hit.geomID = RTC_INVALID_GEOMETRY_ID;
      rtcIntersect1(scene, &a);
      ids[y * w + x] =
          a.hit.geomID == RTC_INVALID_GEOMETRY_ID ? -1 : int(a.hit.geomID);
    }
}
