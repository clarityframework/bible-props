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
  float mat, tint;
  V local;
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
  V sky(V d) const {
    float t = sat(d.z);
    if (hour == 9)
      return {0, 0, 0};
    if (hour == 3)
      return V{.004f, .008f, .019f} * (1.16f - t);
    V blue = hour == 1 ? V{.329, .497, .773} : V{.398, .527, .68};
    V horizon = hour == 1 ? V{1.441, 1.321, 1.19} : V{1.78, 1.273, .716};
    V q = d * V{6.4f, 7.2f, 18.3f};
    float cloud = noise(q) + .46f * noise(q * 2.97f) + .21f * noise(q * 5.98f) +
                  .086f * noise(q * 13.1f);
    if (hour == 8)
      return mix(V{.106f, .329f, .652f}, V{1.66f, 1.61f, 1.53f},
                 powf(1 - t, 4.f)) +
             white * (.783f * curve(sat(cloud + .153f)));
    return mix(blue, horizon, powf(1 - t, 4.f)) +
           white * (sat(cloud + .14f) * .29f);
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
    V key = cfg[5];
    V sun = hour == 0   ? V{3.677, 2.308, 1.214}
            : hour == 1 ? V{2.231, 1.872, 1.592}
                        : V{2.132, 1.518, .863};
    V diffuse = hour == 0   ? V{.229, .316, .478}
                : hour == 1 ? V{.313, .404, .571}
                            : V{.234, .282, .393};
    V color = mat.color * (a.tint * a.tint);
    if (mat.power > 0) {
      if (hour == 8)
        return {};
      if (mat.mode == 11) {
        V z = a.local * (1 - u - w) + b.local * u + c.local * w;
        float glow = powf(sat(-n.dot(d)), .59f);
        return mix(V{.286f, .191f, .445f},
                   mix(V{3.55f, .647f, .031f}, V{14.65f, 5.53f, .953f},
                       glow * sat(1.3f - z.z * .71f)),
                   curve(sat(z.z * 5.2f)));
      }
      return V{6.6f, 1.55f, .092f};
    }
    if (hour == 7) {
      sun = V{2.85f, 1.94f, 1.057f};
      diffuse = V{.196f, .247f, .38f};
    }
    if (hour == 6) {
      sun = V{2.682f, 1.902f, 1.143f};
      diffuse = V{.223f, .318f, .428f};
    }
    V world_p = p;
    p = a.local * (1 - u - w) + b.local * u + c.local * w;
    if (hour == 5) {
      sun = V{3.821f, 2.39f, 1.38f};
      diffuse = V{.36f, .433f, .572f};
    }
    if (hour == 4) {
      sun = V{3.34f, 2.65f, 1.93f};
      diffuse = V{.285, .351, .53};
    }
    float near1 = sat((25 - dist) / 20.f);
    V g = V{fabsf(n.x), fabsf(n.y), fabsf(n.z)};
    float t0 = noise(p * 1.31f), t1 = noise(p * 3.91f), t2 = noise(p * 12.35f),
          fine = noise(p * 49.77f);
    float grit = noise(p * 179.43f) * near1;
    float sand = noise(p * 432.11f) * near1;
    float pit = sat((grit * .74f + fine * .60f + sand * .38f - .61f) * 3.12f);
    float macro = t0 * .31f + t1 * .29f + t2 * .43f + fine * .29f;
    V perturb = V{grit + .37f * t2, sand + .32f * fine, fine + .41f * grit};
    float bump = .131f;
    if (mat.mode == 1) {
      float warp = .011f * t2 + .022f * t1 + .0031f * fine;
      float u = (g.x > .7f ? p.y : p.x);
      bool post = g.z < .72f;
      if (post && fabsf(p.x) < 1.79f && p.y < 2.14f && p.y > 0.f)
        u = p.x + p.y;
      float along = post ? p.z : p.y;
      V q{(u + warp) * 76, along * 2.5f, post ? 2.f : 5.f};
      float fibre =
          noise(q) + .61f * noise(q * 2.583f) + .54f * noise(q * 3.3f);
      float cut = powf(sat(fibre * .62f - .11f), 3);
      color =
          color * V{1 + .293f * macro, 1 + .254f * macro, 1 + .176f * macro} *
          max(.181f,
              1.03f - .191f * fibre - .57f * cut + .13f * grit + .103f * sand);
      bump = .08f + .14f * cut;
    } else if (mat.mode == 7) {
      float f =
          noise(p * 96.1f) + .72f * noise(p * 225.f) + .47f * noise(p * 458.f);
      color = color * V{1 + .174f * t2, 1 + .21f * t2, 1 + .257f * t2} *
              max(.33f, 1 + .127f * f + .092f * grit);
      bump = .042f;
    } else if (mat.mode == 8) {
      float line = noise(p * V{7.124f, 8.93f, 659.f}) + .32f * grit;
      color = color * max(.28f, 1 + .203f * line + .213f * t2 + .132f * grit);
      bump = .113f;
    } else if (mat.mode == 3) {
      float x = g.x > .58f ? p.y : p.x, y = g.z > .66f ? p.y : p.z;
      float pick = cosf(x * 3251 + t2 * .4f) * cosf(y * 2927 + fine * .32f) *
                   sat((1.2f - dist) * 1.1f);
      color = color * max(.24f, 1 + .172f * macro + .122f * fine +
                                    .126f * sand + .115f * pick + .17f * grit);
      bump = .066f;
    } else if (mat.mode == 4) {
      float fall =
          sat(.27f - p.z * .39f + noise(p * V{5.8f, 6.3f, .69f}) * .32f +
              .29f * t1 + .21f * fine);
      float stain = .24f * macro + .106f * grit - .38f * fall - .17f * pit;
      float chip = sat((t1 * .38f + fine * .32f + t2 * .33f + grit * .25f +
                        sand * .134f - .366f) *
                       5.8f);
      color = color * V{1 - .117f * fall, 1 - .31f * fall, 1 - .46f * fall} *
              max(.2f, 1 + stain - chip * .32f);
      bump = .079f + .21f * chip + .14f * pit;
    } else if (mat.mode == 0) {
      float tool = noise(V{p.x * 42.1f + p.y * 51.1f, p.z * 14, p.z * 43});
      float tracks = sinf((p.x * .534f + p.y * .613f + p.z * .686f +
                           .008f * t2 + .004f * fine) *
                          675.f);
      float scar = noise(p * V{32.13, 37.714, 14}) * .35f +
                   .405f * noise(p * 76.08f) + .396f * noise(p * 146.27f) +
                   .29f * grit;
      float spall = sat((scar - .332f - .246f * t1) * 3.06f);
      float groove = powf(sat(tracks), 3) * sat(.56f + tool) * near1;
      float rain = noise(p * V{6.93f, 9.96f, .481f}) +
                   .37f * noise(p * V{28, 34, 1.34f});
      float damp = sat(.29f + rain - .149f * p.z + .312f * macro + .36f * fine);
      float edge = sat(.67f - p.z * 1.49f + .31f * t2);
      float patina = .93f * damp + .454f * edge;
      color = color *
              max(.137f, 1 + .31f * macro + .134f * grit + .123f * sand -
                             .49f * pit - .17f * groove) *
              V{1 - .284f * patina, 1 - .411f * patina, 1 - .531f * patina};
      bump = .133f + .42f * pit + .196f * groove + .264f * spall;
      color = color * (1 - .344f * spall + .065f * grit);
    } else {
      color =
          color * max(.174f, 1 + .186f * macro + .188f * fine + .174f * grit);
      bump = .078f;
    }
    if (mat.mode == 10) {
      float z = p.z, x = p.x;
      float edge =
          min(fabsf(4.65f - fabsf(x)), min(fabsf(z - .26f), fabsf(18.26f - z)));
      float courses =
          .74f * noise(p * V{3.5f, 1, 16}) + .31f * noise(p * V{5.7f, 1, 66});
      float line = cosf(6.2831f * (z * 1.651f + sin(x * 4.71f) * .3f));
      float rhombus = fabsf(fabsf(remainderf(x, .82f)) / .41f +
                            fabsf(remainderf(z, .96f)) / .48f - 1);
      float yarn =
          noise(p * V{.814f, 1, 657}) + .52f * noise(p * V{538, 1, 3.19f});
      float pick =
          cosf(z * 796.f + courses * .51f) * cosf(x * 831.f + fine * .35f);
      float close = sat((8.3f - dist) * .217f);
      V blue = {.032f, .058f, .143f}, gold = {.707f, .431f, .155f},
        red = {.402f, .039f, .042f};
      color = mix(color, red, .32f + .22f * t0 + .113f * line);
      if (rhombus < .048f || (rhombus < .172f && rhombus > .131f))
        color = mix(color, gold, .146f);
      if (edge < .56f)
        color = mix(blue, red, sat((edge - .5f) * 12.f));
      if ((edge < .472f && edge > .426f) || (edge < .11f && edge > .075f) ||
          (edge > .578f && edge < .607f))
        color = gold;
      if (edge > .157f && edge < .398f) {
        float pos = fabsf(x) > 4.03f ? z : x;
        float diamond = fabsf(fabsf(remainderf(pos, .395f)) / .194f +
                              fabsf(edge - .277f) / .128f - 1.f);
        if (diamond < .18f || diamond > .749f)
          color = gold;
        else if (diamond > .35f && diamond < .62f)
          color = red;
      }
      color =
          color * max(.307f, 1 + .13f * macro + .072f * courses + .124f * fine +
                                 (.161f * yarn + .238f * pick) * close);
      bump = .062f + .087f * close;
    }
    p = world_p;
    if (mat.mode == 6)
      bump = .0023f;
    V n2 = (n + perturb * bump).unit();
    V direct{};
    float ambient = 0;
    V t = n.cross(g.z > .95f ? V{1, 0, 0} : up).unit(), bt = n.cross(t);
    float phase = seed * 6.2831853f;
    V solarX = key.cross(up).unit(), solarY = key.cross(solarX);
    for (int i = 0; i < ns; ++i) {
      float q = (i + .5f) / ns, l = phase + i * 2.3999632f;
      float sx = cosf(l) * sqrtf(q), sy = sinf(l) * sqrtf(q);
      V dir = (key + (solarX * sx + solarY * sy) * .00465f).unit();
      if (hour != 3 && n.dot(dir) > 0)
        direct =
            direct + white * (sat(dir.dot(n2)) * visibility(start, dir, 90));
      V hemi = t * sx + bt * sy + n * sqrtf(1 - q);
      ambient += visibility(start, hemi,
                            i % 4 == 0   ? .23f
                            : i % 4 == 2 ? 4.26f
                                         : 1.49f);
    }
    direct = direct * (1.f / ns);
    ambient /= ns;
    V bounce = hour == 1 ? V{.327, .209, .122} : V{.259, .162, .095};
    float ao = .147f + .853f * ambient;
    if (hour == 4)
      ao *= 1.27f;
    V light = sun * direct + diffuse * ((.572f + .368f * n.z) * ao) +
              bounce * ao * (.831f - .54f * n.z);
    float gloss =
        powf(sat(n2.dot((key - d).unit())), 36) * direct.x * (1 - mat.rough);
    V lit = color * light + sun * (gloss * (mat.mode == 5 ? .72f : .267f));
    if (mat.mode == 10) {
      float rim = powf(1 - sat(-n.dot(d)), 3.6f);
      lit = lit * 1.27f + V{.23f, .062f, .047f} * (rim * (.11f + .498f * ao));
    }
    if (hour == 6)
      lit = lit * (mat.mode == 10 ? .972f : .47f);
    if (hour == 7)
      lit = lit * .63f;
    if (hour == 3 || hour == 6 || hour == 7 || hour == 9) {
      if (hour == 3 || hour == 9)
        lit = {0, 0, 0};
      for (int j = 0; j < int(cfg[4].z); j++) {
        V l = cfg[j + 6] - p;
        float r = l.len();
        if (r > (hour == 6 ? 8.15f : 3.941f))
          continue;
        V dir = l.unit();
        float hit = visibility(start, dir, max(.01f, r - .078f));
        float power = (hour == 6   ? 1.45f
                       : hour == 9 ? .292f
                                   : .086f) /
                      (.069f + r * r);
        float gain = hit * sat(dir.dot(n2)) * power;
        float scatter =
            ao * (hour == 6 ? .277f : .024f) / (.21f + .81f * r * r);
        float gloss = powf(sat(n2.dot((dir - d).unit())), 24) *
                      (1 - mat.rough) * gain * .64f;
        lit = lit + (color * (gain + scatter) + white * gloss) *
                        V{1.63f, .721f, .237f};
      }
    }
    if (mat.mode == 6 && first) {
      V dir = (d - n * (2.f * d.dot(n))).unit();
      lit = mix(lit * .36f, sample(start + up * .001f, dir, seed, false),
                .28f + .65f * powf(1 - sat(-d.dot(n)), 4.f));
    }
    if (hour == 4 && first) {
      float density = 0;
      const V *plume = cfg + 6 + int(cfg[4].z);
      for (int q = 0; q < int(cfg[4].x); q++) {
        V dx = plume[2 * q] - eye;
        float t = dx.dot(d);
        if (t < 0 || t > dist + .15f)
          continue;
        V diff = dx - d * t;
        V a = plume[2 * q + 1];
        float norm = (diff.x * diff.x + diff.y * diff.y) / (a.x * a.x) +
                     diff.z * diff.z / (a.y * a.y);
        if (norm >= 1)
          continue;
        float cover = 1 - norm;
        density += a.z * cover * cover * sat((dist - t + .16f) / .46f);
      }
      if (density > 0) {
        float f = .86f + noise(d * 94) * .17f + noise(d * 241) * .08f;
        lit = mix(lit, V{.95f, .708f, .42f}, 1 - expf(-density * f));
      }
    }
    float amount = hour == 6 ? .0003f : hour == 7 ? .0001f : .00273f;
    amount =
        1 - expf(-max(0.f, dist - 3) * amount * (1.f + sat((dist - 20) / 20)));
    return mix(lit, sky(d) * .581f, amount);
  }
};
float encode(float a) {
  a = max(0.f, a);
  return sqrtf(sat(a * (1 + .045f * a) / (1 + .927f * a)));
}
} // namespace
extern "C" int render(const Vertex *v, int nv, const Face *f, int nf,
                      const Material *m, const V *cfg, int hour, int W, int H,
                      int aa, int ns, unsigned char *rgb) {
  static auto dev = rtcNewDevice("threads=4");
  if (!dev)
    return 1;
  auto scene = rtcNewScene(dev);
  World world{scene, v, f, m, cfg, hour, ns};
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
          if (aa == 2 && (j + i) % 2)
            continue;
          V d = (cfg[1] + cfg[2] * (x + (i + .5f) / aa - W * .5f) +
                 cfg[3] * (H * .5f - y - (j + .5f) / aa))
                    .unit();
          color =
              color +
              world.sample(cfg[0], d,
                           rnd((x * aa + i) * 16759u + (y * aa + j) * 196727u));
        }
      float u = (x + .5f) / W - .5f, w = (y + .5f) / H - .5f;
      color = color * ((1.164f - .616f * u * u - .481f * w * w) /
                       (aa == 2 ? 2 : aa * aa));
      if (hour == 8 || hour == 9) {
        reinterpret_cast<V *>(rgb)[y * W + x] = color;
        continue;
      }
      auto o = rgb + (y * W + x) * 3;
      o[0] = 255 * encode(color.x) + .5f;
      o[1] = 255 * encode(color.y) + .5f;
      o[2] = 255 * encode(color.z) + .5f;
    }
  rtcReleaseScene(scene);
  return 0;
}

extern "C" void develop(const V *day, const V *lamp, unsigned char *frame,
                        int count, float sky) {
#pragma omp parallel for
  for (int j = 0; j < count; j++) {
    V p = day[j] * sky + lamp[j];
    frame[3 * j] = 255 * encode(p.x) + .5f;
    frame[3 * j + 1] = 255 * encode(p.y) + .5f;
    frame[3 * j + 2] = 255 * encode(p.z) + .5f;
  }
}
