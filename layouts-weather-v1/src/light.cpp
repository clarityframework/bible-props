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
V amber, aircolor, hot, high;
float drizzle, wet, eclipse, wind, cloudSpan, shift;
float stars(float x, float y, float salt) {
  float a = floorf(x), b = floorf(y);
  int cell = int(a) * 27449 + int(b) * 61 + int(salt);
  float X = fract(x) - .35f - .30f * rand01(cell),
        Y = fract(y) - .35f - .30f * rand01(cell + 1);
  float v = rand01(cell + 2);
  return (.24f + 6 * powf(v, 7)) *
         expf(-(.72f - v * .55f) * 1300 * (X * X + Y * Y));
}
V air(V d) {
  float t = sat(d.z);
  float sunray = sat(dot(d, sun));
  float amp = fBm(d.x * 4.6f + 5 * d.z + shift, 6 * d.y + 4 * d.z);
  float cum = fBm(6 * d.x + 1.5f * amp + shift, 15 * d.z + 4 * d.y + 2 * amp);
  float ripple = field(11 * d.x + 5 * cum, 38 * d.z + 3 * amp);
  float cover =
      ease(2.18f * (cum * .7f + .43f * amp + .14f * ripple + skyweight - .68f));
  V sky = mix(hot, high, sat(sqrtf(t) * 1.25f));
  V c = mix(sky, sky * V{.495f, .54f, .65f} * (.17f + .53f * cum),
            cover * sat(.16f + 5 * t));
  if (world == 10) {
    // A fixed celestial sphere with an invented dust lane and two stellar
    // populations.
    float phase = atan2f(d.x, d.y);
    float e = asinf(t);
    float strip =
        expf(-46 * sq(.54f * d.x + .73f * d.z - .24f + .092f * (amp - .52f)));
    float halo = strip * sat(cum * .98f + amp - .57f);
    float st = stars(phase * 43, e * 43, 732) +
               stars(phase * 139, e * 139, 177) * (.157f + halo);
    return c + V{.77, .817, 1} * ((st + .113f * halo) * ease(t * 7));
  }
  if (eclipse > .0f) {
    float angle = length(d - sun), r = eclipse, q = angle / r;
    V radial = (d - sun) / max(angle, .0001f);
    float corona =
        expf(-max(0.f, q - 1) * 1.79f) *
        (.22f + .57f * field(13 * radial.x, 14 * radial.z + 8 * radial.y));
    float disk = ease((q - .985f) * 26);
    return mix(V{.001f, .0011f, .0021f},
               c + V{1, .812, .51} * (corona + 1.92f * expf(-sq((q - 1) * 10))),
               disk);
  }
  if (world == 9) {
    float arc = acosf(clamp(-dot(sun, d), -1.f, 1.f)) - .722f;
    float strength = .128f * ease(t * 9) * ease((cum - .192f) * 3);
    c = c + V{expf(-sq((arc - .011f) * 89)), expf(-sq(arc * 89)),
              expf(-sq((arc + .011f) * 89))} *
                strength;
  }
  return c + amber * ((.25f * powf(sunray, 26) + .794f * powf(sunray, 480) +
                       7 * ease((sunray - .99994f) * 30000)) *
                      (1 - .73f * cover));
}
float weatherShadow(V p) {
  if (world != 7 && world != 1 && world != 12)
    return 1;
  V v = p + sun * ((16 - p.z) / max(.15f, sun.z));
  float u = v.x / cloudSpan + shift, z = v.y / cloudSpan;
  float edge = fBm(u, z) * .58f + .39f * field(u * 1.56f, z * .77f);
  return .09f + .91f * ease(6.45f * (edge - (world == 1 ? .49f : .403f)));
}
V precipitation(V d, V c, float t) {
  if (drizzle <= .001f)
    return c;
  float az = atan2f(d.x, d.y);
  float lit = 0;
  for (int i = 1; i <= 3; i++) {
    if (t < .81f * i)
      break;
    float a = (az + wind * d.z) * 48 * i, b = d.z * (world == 8 ? 11 : 48) * i;
    int id = int(floorf(a)) * 19267 + int(floorf(b)) * 37 + i * 17783;
    float k = rand01(id);
    if (k < drizzle) {
      float x = fract(a) - .17f - .66f * rand01(id + 3),
            y = fract(b) - .29f - .42f * rand01(id + 6);
      float streak = world == 8 ? expf(-388 * x * x - 39 * y * y)
                                : expf(-147 * (x * x + y * y));
      lit += streak;
    }
  }
  return c + V{.71, .86, 1} * (lit * (world == 8 ? .381f : .94f));
}
V shade(V o, V d, int seed, int bounce = 0) {
  RTCRayHit rh{};
  rh.ray = ray(o, d);
  rh.hit.geomID = RTC_INVALID_GEOMETRY_ID;
  rtcIntersect1(scene, &rh);
  auto hit = rh.hit;
  if (hit.geomID == RTC_INVALID_GEOMETRY_ID)
    return precipitation(d, air(d), 1000);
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
  if (world == 4)
    fog = hot;
  float fogAmount =
      1 -
      expf(-haze * t *
           (world == 4 ? (.93f + 1.84f * expf(-1.34f * max(0.f, z))) : 1.f));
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
  float bright = sat(dot(n, sun)) * weatherShadow(p);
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
  if (q.k == 6 && world != 10 && world != 5)
    lit = lit + amber * (.33f * sq(dot(n, sun)));
  if (q.k == 8 || q.k == 9) {
    float bed = fBm(x * 3.6f, y * 3.6f);
    float a = x * 5.6f + .33f * bed, b = y * 5.6f;
    float dist = 1.6f;
    float second = 1.6f;
    for (int i = -1; i <= 1; i++)
      for (int j = -1; j <= 1; j++) {
        int id = (int(floorf(a)) + i) * 25357 + (int(floorf(b)) + j) * 19;
        float l =
            sq(fract(a) - i - rand01(id)) + sq(fract(b) - j - rand01(id + 7));
        if (l < dist) {
          second = dist;
          dist = l;
        } else
          second = min(second, l);
      }
    float crack = ease((second - dist) * 19);
    if (q.k == 8) {
      float tip = fract(17 * x) - .5f;
      float spot = fract(17 * y) - .5f;
      float drops = field(floorf(x * 17) + 19, floorf(y * 17));
      float dot = ease((.04f - tip * tip - spot * spot) * 55) *
                  (drops > .79f ? 1.f : 0.f);
      base = base *
             ((.95f - (.72f - .427f * ease((t - 4.6f) * .42f)) * (1 - crack)) *
              (.48f + bed) * (1 - .799f * dot));
    } else {
      base = base * (.69f + .34f * bed + .17f * crack);
    }
    if (wet > .0f && bounce == 0) {
      float amount = ease((bed - .306f) * 4.71f) * wet;
      V N = unit(
          V{.043f * (bed - .5f), .031f * (field(y * 29, x * 25) - .5f), 1});
      V refl = shade(h, d - N * (2 * dot(d, N)), seed, 1);
      V diffuse = base * lit;
      return mix(mix(diffuse,
                     diffuse * .201f +
                         refl * (.172f + .66f * powf(1 - sat(-dot(d, N)), 4)),
                     amount),
                 fog, sat(fogAmount * .93f));
    }
  }
  if (q.k == 10) {
    float phase =
        sin(8.45f * (x + .31f * y + .047f * field(x * 1.51f, y * 1.47f)));
    base =
        base * ((.687f + .33f * phase) * (.33f + field(1.55f * x, 1.9f * y)));
  }
  if (world == 2 && n.z > .23f && q.k != 0)
    base = mix(base, V{.86, .89, .98}, ease((n.z - .23f) * 2.43f));
  V radiance = base * lit + amber * edge * .37f;
  if (q.k == 7)
    radiance = radiance + base * 2.45f;
  return precipitation(
      d, mix(radiance, fog, sat(fogAmount * (world == 4 ? 1.f : .82f))), t);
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
  drizzle = camera[9].x;
  wet = camera[9].y;
  eclipse = camera[9].z * .01745329f;
  wind = tanf(camera[10].x * .01745329f);
  cloudSpan = camera[10].y;
  shift = camera[10].z;
  float focus = w * camera[3].x / 36;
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
  float focal = w * camera[3].x / 36;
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
