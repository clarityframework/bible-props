// Headless perspective renderer. Direct soft lights, visibility, reflection and
// thin glass.
#include <embree4/rtcore.h>

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
using namespace std;
namespace {
struct V {
  float x, y, z;
  V operator+(V v) const { return {x + v.x, y + v.y, z + v.z}; }
  V operator-(V v) const { return {x - v.x, y - v.y, z - v.z}; }
  V operator*(float k) const { return {x * k, y * k, z * k}; }
  V operator*(V v) const { return {x * v.x, y * v.y, z * v.z}; }
  float dot(V v) const { return x * v.x + y * v.y + z * v.z; }
  V cross(V v) const {
    return {y * v.z - z * v.y, z * v.x - x * v.z, x * v.y - y * v.x};
  }
  float len() const { return sqrtf(dot(*this)); }
  V unit() const { return *this * (1.f / max(1e-12f, len())); }
};
struct Vertex {
  V p, n;
  float mat;
};
struct Face {
  int v[3];
};
struct Material {
  V color;
  float rough, metal, mode, power;
};
const V white{1, 1, 1}, up{0, 0, 1};
float sat(float a) { return clamp(a, 0.f, 1.f); }
float curve(float t) { return t * t * (3 - 2 * t); }
V mix(V a, V b, float x) { return a + (b - a) * x; }
uint32_t hash32(uint32_t x) {
  x ^= x >> 16;
  x *= 0x7feb352d;
  x ^= x >> 15;
  x *= 0x846ca68b;
  x ^= x >> 16;
  return x;
}
float rnd(uint32_t x) { return (hash32(x) >> 8) * 5.9604645e-8f; }
float noise(V p) {
  int x = floorf(p.x), y = floorf(p.y), z = floorf(p.z);
  uint32_t s = x * 23437u + y * 253469u + z * 195121u;
  float a = curve(p.x - x), b = curve(p.y - y), c = curve(p.z - z);
  auto row = [&](uint32_t k) { return rnd(k) * (1 - a) + rnd(k + 23437u) * a; };
  auto plane = [&](uint32_t k) {
    return row(k) * (1 - b) + row(k + 253469u) * b;
  };
  return (plane(s) * (1 - c) + plane(s + 195121u) * c) * 2 - 1;
}
struct World {
  RTCScene scene;
  const Vertex* v;
  const Material* mat;
  const V* config;
  vector<Face> tris[2];
  float time;
  V sky(V d) const {
    float h = sat(d.z);
    V rim = time < 1 ? mix({.037, .061, .105}, {.475, .335, .257}, time)
                     : mix({.475, .335, .257}, {1.166, .854, .528}, time - 1);
    V high = time < 1 ? mix({.006, .013, .033}, {.037, .078, .173}, time)
                      : mix({.037, .078, .173}, {.177, .312, .515}, time - 1);
    float k = powf(1 - h, 6.24f);
    V c = mix(high, rim, k);
    V q = V{d.x * 1.4f, d.y * 1.4f, .1f} * (1.f / (.08f + h));
    float cloud = noise(q * .89f) + .58f * noise(q * 2.11f) +
                  .31f * noise(q * 4.9f) + .18f * noise(q * 9.2f);
    c = c * (.96f + cloud * .127f) +
        V{1, .74, .45} * (sat(.2f + cloud) * k * time * .032f);
    if (d.z < 0) c = c * (.18f + .69f * expf(15 * d.z));
    return c;
  }
  float visible(V p, V d, float range) const {
    RTCRay r{};
    r.org_x = p.x;
    r.org_y = p.y;
    r.org_z = p.z;
    r.dir_x = d.x;
    r.dir_y = d.y;
    r.dir_z = d.z;
    r.tnear = .00028f;
    r.tfar = range;
    r.mask = 1;
    rtcOccluded1(scene, &r);
    return r.tfar < 0 ? 0.f : 1.f;
  }
  V sample(V p, V d, float seed, int bounce, int panes, V* mist) const {
    RTCRayHit r{};
    r.ray.org_x = p.x;
    r.ray.org_y = p.y;
    r.ray.org_z = p.z;
    r.ray.dir_x = d.x;
    r.ray.dir_y = d.y;
    r.ray.dir_z = d.z;
    r.ray.tnear = .00029f;
    r.ray.tfar = 238;
    r.ray.mask = panes < 4 ? 3 : 1;
    r.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene, &r);
    if (r.hit.geomID == RTC_INVALID_GEOMETRY_ID) return sky(d);
    float dist = r.ray.tfar;
    V pos = p + d * dist;
    auto& f = tris[r.hit.geomID][r.hit.primID];
    const Vertex &a = v[f.v[0]], &b = v[f.v[1]], &c = v[f.v[2]];
    float u = r.hit.u, w = r.hit.v;
    V n = (a.n * (1 - u - w) + b.n * u + c.n * w).unit();
    if (n.dot(d) > 0) n = n * (-1);
    if (n.dot(n) < .1f) n = d * (-1);
    const Material& m = mat[int(a.mat)];
    int mode = m.mode;
    V be = pos + n * .00046f;
    V col = m.color;
    float rough = m.rough;
    float glint = powf(1.f - sat(-n.dot(d)), 5);
    V reflected = d - n * (2 * n.dot(d));
    if (mode == 3 || mode == 12) {
      float lum =
          m.power * (mode == 12 ? 1.f - .29f * time : 1.f - .081f * time);
      return col * lum;
    }
    if (mode == 7 || mode == 8) {
      V beyond = sample(pos + d * .00044f, d, seed, bounce, panes + 1, mist);
      V refl = bounce ? sky(reflected)
                      : sample(be, reflected, seed, 1, panes + 1, nullptr);
      float lit = 0;
      for (int j = 0; j < 4; j++) {
        V dl = config[4 + j] - pos;
        float l = dl.len();
        dl = dl * (1 / l);
        if (l < 14) {
          float vis = visible(be, dl, l - .12f);
          lit += vis * (.24f + powf(max(0.f, dl.dot(reflected)), 260.f) * 8.f) *
                 30 / (l * l);
        }
      }
      if (mode == 8 && mist && mist->z == 0 && std::abs(pos.x) < 1.2f &&
          std::abs(pos.y) < 1.5f)
        *mist = V{pos.x, pos.y, 1 + lit * .42f};
      V dust = V{.72, .83, 1} *
               (lit * (.064f + .032f * sat(noise(pos * 1156.f) + .32f)));
      float glass = (mode == 8 ? .054f : .107f) + glint * .63f;
      return mix(beyond * V{.905, .958, .963}, refl, glass) + dust;
    }
    V rgb = col;
    float pat = noise(pos * 1.7f), roughness = noise(pos * 13.f),
          fine = noise(pos * 403.f);
    float grit = noise(pos * 103.f), bump = .018f;
    if (mode == 9 || mode == 10) {
      float chip = noise(pos * 161.f) + .55f * fine;
      rgb = rgb * (1 + .177f * pat + .14f * roughness + .33f * grit +
                   .285f * fine - .29f * sat(-chip - .41f));
      rough = .54f + .31f * sat(.51f + .42f * pat + .42f * grit);
      if (mode == 10)
        rgb = mix(V{.085, .08, .074}, rgb,
                  sat(1 + .92f * grit + .63f * roughness + .62f * fine));
      bump = .113f;
    } else if (mode == 1) {
      // Scattered grit, salt along the sill, occasional tangential scratches.
      float dust = sat((.58f - pos.z) * 1.72f + .07f + .087f * roughness);
      float pits = sat((noise(pos * 1700.f) - .63f) * 4.6f);
      float line = sat(1 - abs(noise(pos * V{3.f, 2.f, 39.f})) * 82.f) *
                   sat((grit + .4f) * .69f);
      rgb = mix(rgb, V{.194, .149, .104}, sat(.38f * dust + .115f * pits));
      rgb = rgb * (1.f + pat * .053f + .053f * grit + .075f * fine) +
            white * (line * .095f);
      rough += .214f * dust + .09f * pits;
      bump = .006f + .021f * dust;
    } else if (mode == 4) {
      float weave = cosf(3750.f * (pos.x + pos.z)) *
                    sinf(3850.f * (pos.y - pos.z * .43f));
      rgb = rgb *
            (1 + .118f * weave + .15f * fine + .093f * grit + .07f * roughness);
      bump = .081f;
    } else if (mode == 5) {
      float runs = noise(pos * V{22, 22, 1.11f});
      rgb = rgb * (1 + .047f * pat + .058f * roughness + .08f * grit +
                   .087f * fine + .042f * runs);
      bump = .044f;
    } else if (mode == 6) {
      rgb = rgb * (1 + .15f * grit + .18f * fine) +
            V{.01, .008, .006} * sat(1 - 2.72f * pos.z + roughness * .76f);
      bump = .067f;
    } else if (mode == 11) {
      rgb = rgb * (1 + .22f * roughness + .191f * grit + .113f * pat);
      bump = .133f;
    } else
      rgb = rgb * (1 + .07f * grit + .055f * fine);
    V normal =
        (n + V{noise(pos * 317.f), fine, noise(pos * 675.f)} * bump).unit();
    float rad = 6.2831853f * seed;
    float h = cosf(rad), k = sinf(rad);
    // Visible fraction of the hemisphere, sampled in two distance ranges.
    float occ = 0;
    if (bounce)
      occ = .62f;
    else {
      V tangent = n.cross(abs(n.z) > .9f ? V{1, 0, 0} : up).unit(),
        bit = n.cross(tangent);
      float x = h, y = k;
      for (int j = 0; j < 5; j++) {
        float r = (j + .49f) * .20f;
        V l = n * sqrtf(1 - r) + (tangent * x + bit * y) * sqrtf(r);
        occ += .2f * visible(be, l, j % 2 ? .39f : 3.14f);
        float next = -.73736888f * x - .67549029f * y;
        y = .67549029f * x - .73736888f * y;
        x = next;
      }
    }
    V env = time < 1 ? mix({.064, .083, .131}, {.158, .197, .286}, time)
                     : mix({.158, .197, .286}, {.474, .512, .598}, time - 1);
    float skyfactor = .73f + .27f * normal.z;
    V indirect = env * ((.15f + .85f * occ) * skyfactor);
    V direct{}, spec{};
    float shine = 2.f / (rough * rough * rough * rough + .001f);
    V f0 = mix(white * .034f, rgb, m.metal * .74f);
    for (int i = 0; i < 8; i++) {
      V l = config[i + 4] - pos;
      float s = l.dot(l);
      if (s > (i < 4 ? 620.f : 144.f)) continue;
      const float radius = i < 4 ? .052f : .28f;
      l = l + V{h, k, .011f} * radius;
      float len = l.len();
      l = l * (1 / max(len, .0001f));
      float facing = normal.dot(l);
      if (facing < 0 && mode != 11) continue;
      float cutoff = i < 4 ? sat(-l.z * (-2.33f)) : sat(l.z * 3.91f + .17f);
      float vis = visible(be, l, len - .14f);
      V strength =
          i < 4 ? V{.848, .934, 1} * ((1 - .175f * time) * 85.f / (s + 2.44f))
                : V{1, .654, .379} * (25.f / (s + 1.83f));
      strength = strength * cutoff;
      float bright = mode == 11 ? .29f + .71f * abs(facing) : sat(facing);
      direct = direct + strength * (bright * (.055f + .945f * vis));
      if (vis > 0 && facing > 0) {
        V half = (l - d).unit();
        float q = powf(sat(half.dot(normal)), shine);
        V fres = mix(f0, white, powf(1 - sat(half.dot(l)), 5));
        spec = spec + strength * fres * (q * (shine + 2) * .082f);
      }
    }
    if (abs(pos.x) < .771f && pos.z > .18f && pos.z < 1.338f &&
        abs(pos.y) < 1.284f) {
      float f = sat(.3f + .7f * normal.dot(V{.1, .63, .76}));
      indirect = indirect + V{.405, .363, .321} * (f * (.41f + occ * .59f));
    }
    if (mode == 11) rgb = rgb * (.62f + sat(.49f + noise(pos * 36.f)) * .52f);
    V result = rgb * (direct + indirect) * (1 - .37f * m.metal) + spec;
    if (mode == 4) result = result + rgb * (.09f * glint);
    if (rough < .57f || mode == 1 || mode == 2 || mode == 13 || mode == 14) {
      V reflect = bounce ? sky(reflected) * occ
                         : sample(be, reflected, seed, 1, 0, nullptr);
      float g = mode == 13   ? .92f
                : mode == 14 ? .21f
                : mode == 1  ? .177f
                : mode == 2  ? .255f
                             : .035f;
      result =
          mix(result, reflect, sat((g + glint * .61f) * (1 - .54f * rough)));
    }
    return mix(result, env * .77f, 1 - expf(-.0037f * dist));
  }
};

float encode(float f) {
  f = max(f, 0.f);
  float y = f * (1 + f * .113f) / (1.f + f);
  return powf(sat(y), .472f);
}
}  // namespace
extern "C" int render(const Vertex* v, int nv, const Face* f, int nf,
                      const Material* m, const V* cfg, float time, int W, int H,
                      int aa, unsigned char* rgb, V* fog) {
  static auto dev = rtcNewDevice("threads=4");
  if (!dev) return 1;
  RTCScene scene = rtcNewScene(dev);
  World world{scene, v, m, cfg, {}, time};
  for (int i = 0; i < nf; i++) {
    int t = m[int(v[f[i].v[0]].mat)].mode;
    world.tris[t == 7 || t == 8].push_back(f[i]);
  }
  for (int i = 0; i < 2; i++) {
    if (world.tris[i].empty()) continue;
    auto g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE);
    rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3,
                               v, 0, sizeof(Vertex), nv);
    rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3,
                               world.tris[i].data(), 0, sizeof(Face),
                               world.tris[i].size());
    rtcSetGeometryMask(g, i + 1);
    rtcCommitGeometry(g);
    rtcAttachGeometryByID(scene, g, i);
    rtcReleaseGeometry(g);
  }
  rtcCommitScene(scene);
  if (rtcGetDeviceError(dev) != RTC_ERROR_NONE) return 2;
#pragma omp parallel for schedule(dynamic, 3)
  for (int y = 0; y < H; y++)
    for (int x = 0; x < W; x++) {
      V color{}, mask{};
      float r = (x + .5f) / W - .5f, t = (y + .5f) / H - .5f;
      for (int j = 0; j < aa; j++)
        for (int i = 0; i < aa; i++) {
          V d = (cfg[1] + cfg[2] * (x + (i + .5f) / aa - W * .5f) +
                 cfg[3] * (H * .5f - y - (j + .5f) / aa))
                    .unit();
          float seed = rnd((x * aa + i) * 16759u + (y * aa + j) * 196727u);
          V surface = world.sample(cfg[0], d, seed, 0, 0, &mask);
          for (int b = 0; b < 4; b++) {
            V p = cfg[b + 4] - cfg[0];
            float len = p.len();
            V l = p.unit();
            float a = (d - l).len();
            if (a < .176f && world.visible(cfg[0], l, len - .176f))
              surface =
                  surface + V{.76, .879, 1} * ((1 - .44f * time) *
                                               (.000152f / (a * a + .000173f)) *
                                               (1 - sat(a / .176f)));
          }
          color = color + surface;
        }
      float gain = (1.058f - .482f * r * r - .246f * t * t) / (aa * aa);
      color = color * gain;
      auto dst = rgb + (x + y * W) * 3;
      dst[0] = 255 * encode(color.x) + .5f;
      dst[1] = 255 * encode(color.y) + .5f;
      dst[2] = 255 * encode(color.z) + .5f;
      fog[x + y * W] = mask;
    }
  rtcReleaseScene(scene);
  return 0;
}
