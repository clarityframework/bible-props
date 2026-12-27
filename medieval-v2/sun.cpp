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
  float mat, tint, s, t;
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
  const Vertex *v;
  const Face *tris;
  const Material *m;
  const V *cfg;
  int hour, ns;
  const unsigned char *leaves;
  float visibility(V pos, V d, float distance) const {
    RTCRay r{};
    r.org_x = pos.x;
    r.org_y = pos.y;
    r.org_z = pos.z;
    r.dir_x = d.x;
    r.dir_y = d.y;
    r.dir_z = d.z;
    r.tnear = .00037f;
    r.tfar = distance;
    r.mask = 1;
    rtcOccluded1(scene, &r);
    return r.tfar < 0 ? 0.f : 1.f;
  }
  V through(V p, V d) const {
    V result = white;
    for (int i = 0; i < 6; ++i) {
      RTCRayHit r{};
      r.ray.org_x = p.x;
      r.ray.org_y = p.y;
      r.ray.org_z = p.z;
      r.ray.dir_x = d.x;
      r.ray.dir_y = d.y;
      r.ray.dir_z = d.z;
      r.ray.tnear = .00071f;
      r.ray.tfar = 225.f;
      r.ray.mask = 1;
      r.hit.geomID = RTC_INVALID_GEOMETRY_ID;
      rtcIntersect1(scene, &r);
      if (r.hit.geomID == RTC_INVALID_GEOMETRY_ID)
        return result;
      auto &pane = m[int(v[tris[r.hit.primID].v[0]].mat)];
      if (pane.mode != 4)
        return {};
      result = result * pane.color * 1.278f;
      p = p + d * (r.ray.tfar + .0021f);
    }
    return {};
  }
  V sky(V d) const {
    float t = sat(d.z);
    V sky = hour == 0 ? V{.209, .407, .642}
                      : (hour == 1 ? V{.362, .489, .673} : V{.013, .035, .121});
    V horizon = hour == 0
                    ? V{1.28, 1.09, .805}
                    : (hour == 1 ? V{1.523, 1.16, .842} : V{.109, .141, .205});
    float k = powf(1 - t, 4.f);
    float cloud = noise(d * 5) + noise(d * 12) * .52f + noise(d * 27) * .34f;
    return mix(sky, horizon, k) + sky * (sat(cloud + .13f) * .44f);
  }
  V sample(V eye, V d, float seed, bool first = true) const {
    RTCRayHit r{};
    r.ray.org_x = eye.x;
    r.ray.org_y = eye.y;
    r.ray.org_z = eye.z;
    r.ray.dir_x = d.x;
    r.ray.dir_y = d.y;
    r.ray.dir_z = d.z;
    r.ray.tnear = .001f;
    r.ray.tfar = 900;
    r.ray.mask = 1;
    r.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene, &r);
    if (r.hit.geomID == RTC_INVALID_GEOMETRY_ID)
      return sky(d);
    const auto &f = tris[r.hit.primID];
    const auto &a = v[f.v[0]], &b = v[f.v[1]], &c = v[f.v[2]];
    const auto &mat = m[int(a.mat)];
    float u = r.hit.u, w = r.hit.v;
    V n = (a.n * (1 - u - w) + b.n * u + c.n * w).unit();
    if (n.dot(d) > 0)
      n = n * (-1);
    if (n.dot(n) < .3f)
      n = d * (-1);
    float dist = r.ray.tfar;
    V p = eye + d * dist;
    V start = p + n * .00072f;
    V key = hour == 0
                ? V{-.594f, -.408f, 1.58f}
                : (hour == 1 ? V{.913f, -.613f, .308f} : V{-.666, .41, .98});
    if (hour == 0 && cfg[4].x < 0)
      key = V{-.954f, -.272f, -cfg[4].x};
    if (hour == 0 && cfg[4].x < 0 && cfg[4].x > -.40f)
      key = V{.233f, -.988f, .622f};
    key = key.unit();
    V sun = hour == 0 ? V{3.422, 2.94, 2.511}
                      : (hour == 1 ? V{3.887, 1.76, .66} : V{.042, .069, .149});
    V diffuse = hour == 0
                    ? V{.192, .249, .307}
                    : (hour == 1 ? V{.169, .222, .331} : V{.012, .023, .054});
    V color = mat.color * (a.tint * a.tint);
    if (mat.mode >= 7) {
      int tx =
          clamp(int((a.s * (1 - u - w) + b.s * u + c.s * w) * 1280), 0, 1279);
      int ty =
          clamp(int((a.t * (1 - u - w) + b.t * u + c.t * w) * 1856), 0, 1855);
      auto *pix = leaves + ((int(mat.mode - 7) * 1856 + ty) * 1280 + tx) * 3;
      V ink{pix[0] / 255.f, pix[1] / 255.f, pix[2] / 255.f};
      color = ink * ink;
    }
    if (mat.mode == 4) {
      float ripple =
          noise(p * 39) * .078f + noise(p * 12) * .136f + noise(p * 2) * .147f;
      float power = hour == 0 ? 1.968f : (hour == 1 ? 1.21f : .049f);
      return color * (power * (1 + ripple * 1.632f)) + sky(d) * .014f;
    }
    V surf = p;
    if (mat.mode == 5) {
      float stripe = noise(p * 4.2f) + .483f * noise(p * 18.21f);
      color = color *
              V{1 + .34f * stripe, 1 + .193f * stripe, 1 + .223f * stripe} *
              (.723f + .427f * noise(p * 124));
    }
    if (mat.mode == 1) {
      V g = V{fabsf(n.x), fabsf(n.y), fabsf(n.z)};
      surf = V{g.x > .72f ? p.x : p.x * .108f, p.y, p.z};
      if (g.z > .8f)
        surf = V{p.x, p.y * .134f, p.z};
    }
    float macro = noise(surf * 1.33f) + .51f * noise(surf * 3.7f) +
                  .41f * noise(surf * 9.4f);
    float fine = noise(surf * 47.4f);
    float fade = 1 - sat((dist - 16) / 39);
    float micro = noise(surf * 157.3f) * fade;
    float dust = noise(surf * 469.11f) * fade;
    float chips = sat((micro + fine * .47f - .595f) * 4.36f);
    float patina = mat.mode >= 7   ? .19f
                   : mat.mode == 1 ? .83f
                   : mat.mode == 2 ? 1.42f
                   : mat.mode == 3 ? .29f
                                   : 1.f;
    color = color * max(.137f, 1 + patina * (.209f * macro + .165f * fine +
                                             .22f * micro + .166f * dust -
                                             .37f * chips));
    if (mat.mode == 1) {
      float curl = noise(surf * 6.83f);
      float rings =
          sinf(98 * surf.x + 35 * surf.z + 81 * surf.y + curl * 2.65f);
      color =
          color * (1 + .147f * rings + .19f * noise(surf * V{86, 101, 165}) +
                   .18f * noise(surf * V{223, 316, 238}));
    }
    float ground = expf(-2.76f * max(0.f, p.z + .36f * macro));
    float stain = sat((macro + .42f * fine - .73f) * 2.1f) * .23f;
    color = color * V{1 - .22f * ground - stain, 1 - .33f * ground - stain,
                      1 - .44f * ground - stain};
    V n2 = (n + V{fine, micro, dust} * (.148f * patina)).unit();
    V direct{};
    float ambient = 0;
    V t = n.cross(fabsf(n.z) > .95f ? V{1, 0, 0} : up).unit(), bt = n.cross(t);
    float phase = seed * 6.2831853f;
    for (int i = 0; i < ns; i++) {
      float q = (i + .5f) / ns, a = phase + i * 2.3999632f;
      float b = sqrtf(q), sx = cosf(a) * b, sy = sinf(a) * b;
      V l = (key + V{sx, sy, 0} * .0052f).unit();
      if (n.dot(l) > 0)
        direct = direct + through(start, l) * sat(l.dot(n2));
      V hemi = t * sx + bt * sy + n * sqrtf(1 - q);
      ambient += visibility(start, hemi, i % 3 == 1 ? .24f : 1.97f);
    }
    direct = direct * (1.f / ns);
    ambient /= ns;
    V bounced = hour == 0   ? V{.084, .055, .029}
                : hour == 1 ? V{.071, .048, .029}
                            : V{.008, .007, .013};
    V light = sun * direct +
              diffuse * ((.637f + .326f * n.z) * (.145f + .855f * ambient)) +
              bounced * (.16f + .84f * ambient) * (.84f - .43f * n.z);
    if (mat.power > 0 && hour == 2)
      return V{3.61f, 1.25f, .315f};
    if (cfg[4].x > 0) {
      V delta = cfg[5] - p;
      float length = delta.len();
      V l = delta.unit();
      float lamp = visibility(start, l, max(.001f, length - .048f)) *
                   (.14f + sat(n2.dot(l))) * cfg[4].x / (1 + length * length);
      light = light + V{1, .685, .428} * lamp;
    }
    if (hour == 2 && cfg[4].z > 0) {
      for (int i = 0; i < int(cfg[4].z); i++) {
        V delta = cfg[6 + i] - p;
        float r2 = delta.dot(delta);
        if (r2 > 75.f)
          continue;
        V l = delta.unit();
        float power = (1.f - r2 / 75.f) *
                      visibility(start, l, max(.001f, sqrtf(r2) - .097f)) *
                      sat(n2.dot(l)) * 2.92f / (r2 + .109f);
        light = light + V{1, .422, .133} * power;
      }
    }
    float gloss =
        powf(sat(n2.dot((key - d).unit())), 29) * direct.x * (1 - mat.rough);
    V lit = color * light + sun * (gloss * .28f);
    if (mat.mode == 6 && first) {
      V normal = (n + V{micro, fine, 0} * .038f).unit();
      V reflect = (d - normal * (2.f * d.dot(normal))).unit();
      V reflected = sample(start + up * .005f, reflect, seed, false);
      lit = mix(lit * .59f, reflected,
                .21f + .6f * powf(1 - sat(-d.dot(normal)), 4.f));
    }
    float amount = 1 - expf(-max(0.f, dist - 4) * cfg[4].y *
                            (1 + .91f * sat((dist - 31) / 66)));
    return mix(lit, sky(d) * (hour == 2 ? .11f : .51f), amount);
  }
};
float encode(float a) {
  a = max(0.f, a);
  return sqrtf(sat(a * (1 + .103f * a) / (1 + .663f * a)));
}
} // namespace
extern "C" int render(const Vertex *v, int nv, const Face *f, int nf,
                      const Material *m, const V *cfg, int hour, int W, int H,
                      int aa, int ns, unsigned char *rgb,
                      const unsigned char *leaves) {
  static auto dev = rtcNewDevice("threads=4");
  if (!dev)
    return 1;
  auto scene = rtcNewScene(dev);
  World world{scene, v, f, m, cfg, hour, ns, leaves};
  auto g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, v,
                             0, sizeof(Vertex), nv);
  rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, f,
                             0, sizeof(Face), nf);
  rtcCommitGeometry(g);
  rtcAttachGeometry(scene, g);
  rtcReleaseGeometry(g);
  rtcCommitScene(scene);
  if (rtcGetDeviceError(dev) != RTC_ERROR_NONE) {
    rtcReleaseScene(scene);
    return 2;
  }
#pragma omp parallel for schedule(dynamic, 3)
  for (int y = 0; y < H; y++)
    for (int x = 0; x < W; x++) {
      V color{};
      for (int j = 0; j < aa; j++)
        for (int i = 0; i < aa; i++) {
          V d = (cfg[1] + cfg[2] * (x + (i + .5f) / aa - W * .5f) +
                 cfg[3] * (H * .5f - y - (j + .5f) / aa))
                    .unit();
          color =
              color +
              world.sample(cfg[0], d,
                           rnd((x * aa + i) * 16759u + (y * aa + j) * 196727u));
        }
      float u = (x + .5f) / W - .5f, w = (y + .5f) / H - .5f;
      color = color * ((1.164f - .616f * u * u - .481f * w * w) / (aa * aa));
      auto o = rgb + (y * W + x) * 3;
      o[0] = 255 * encode(color.x) + .5f;
      o[1] = 255 * encode(color.y) + .5f;
      o[2] = 255 * encode(color.z) + .5f;
    }
  rtcReleaseScene(scene);
  return 0;
}
