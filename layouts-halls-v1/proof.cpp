// CPU study renderer. All coordinates are in metres, up +Z.
#include "math3.hpp"
struct Vtx {
  V p, n, c;
};
struct Tri {
  int a, b, c, mat, id;
};
constexpr V black{.009, .014, .022};
struct Trace {
  RTCDevice device;
  RTCScene s;
  Vtx *v;
  Tri *f;
  Trace(Vtx *a, Tri *b, int nv, int nf) : v(a), f(b) {
    device = rtcNewDevice("threads=4");
    s = rtcNewScene(device);
    auto g = rtcNewGeometry(device, RTC_GEOMETRY_TYPE_TRIANGLE);
    rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3,
                               v, 0, sizeof(Vtx), nv);
    rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, f,
                               0, sizeof(Tri), nf);
    rtcCommitGeometry(g);
    rtcAttachGeometry(s, g);
    rtcReleaseGeometry(g);
    rtcCommitScene(s);
  }
  ~Trace() {
    rtcReleaseScene(s);
    rtcReleaseDevice(device);
  }
  bool clear(V p, V d, float far) const {
    RTCRay q{p.x, p.y, p.z, .0023f, d.x, d.y, d.z, 0, far, ~0u, 0, 0};
    rtcOccluded1(s, &q);
    return q.tfar >= 0;
  }
  V sun, key, accent, aim;
  float strength, night, origin, wet, cloud, haze;
  V sky(V d) const {
    float az = atan2f(d.x, d.y), rise = dot(sun, d);
    V zenith = mix(V{.165, .301, .388}, V{.009, .021, .062}, night);
    V horizon = mix(V{1.52, 1.08, .687}, V{.069, .128, .24}, night);
    V sky = mix(horizon, zenith, ramp(-.03f, .5f, d.z));
    for (int k = 0; k < 3; k++) {
      float t = (.031f + .093f * fb(az * 3 + .1f * k, 8.4f * k + cloud, 5) -
                 k * .042f);
      if (d.z < t) {
        float n = fb(az * 14 + d.z * 9, 17 * d.z + 23 * k, 4);
        V s = mix(V{.553, .571, .504}, V{.105, .144, .159}, k * .422f);
        sky = s * (.711f + .63f * n) * (1 - .91f * night);
      }
    }
    return sky + key *
                     (powf(sat(rise), 17) * .61f + powf(sat(rise), 350) * 4.6f +
                      6 * ramp(.99977f, .99985f, rise)) *
                     (1 - night);
  }
  V shade(V o, V d, int &mask, unsigned seed) const {
    RTCRayHit r{};
    r.ray = {o.x, o.y, o.z, .012f, d.x, d.y, d.z, 0, 96, ~0u, 0, 0};
    r.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(s, &r);
    mask = 0;
    if (r.hit.geomID == RTC_INVALID_GEOMETRY_ID)
      return sky(d);
    Tri face = f[r.hit.primID];
    mask = face.id;
    Vtx a = v[face.a], b = v[face.b], c = v[face.c];
    float u = r.hit.u, z = r.hit.v, w = 1 - u - z, t = r.ray.tfar;
    V p = o + d * t, n = unit(a.n * w + b.n * u + c.n * z),
      rgb = a.c * w + b.c * u + c.c * z;
    if (dot(n, d) > 0)
      n = -n;
    int m = face.mat;
    float x = p.x + .75f * p.y, y = p.z + .53f * p.y;
    if (m == 6) {
      // Porphyry inlay in the plane of the floor. Keep it continuous across
      // cuts.
      float a = p.x * 0.86f + p.y * .51f, b = p.y * .86f - p.x * .51f;
      float X = abs(remainderf(a, 5.76f)), Y = abs(remainderf(b, 5.76f));
      float grid = min(abs(remainderf(a, .96f)), abs(remainderf(b, .96f)));
      float rule = min(X, Y);
      float w = fb(a * .87f, b * .91f, 4);
      float vein =
          abs(sinf(7 * a + 4 * w + 1.77f * b + 2 * fb(2 * x, 2 * y, 3)));
      float cut = max(1.f - ramp(.002f, .007f, grid),
                      1.f - ramp(.006f, .013f, abs(rule - .115f)));
      rgb = rgb * (.752f + .39f * w + .081f * noise(80 * x, 90 * y) -
                   .24f * cut - .186f * (1 - ramp(.03f, .14f, vein)));
      if (rule < .091f || abs(rule - .168f) < .014f)
        rgb = rgb * V{.31, .13, .125};
      if (max(X, Y) < .245f)
        rgb = rgb * V{.41, .76, .75};
    } else if (m == 14) {
      float q = fb(7.2f * x, 39.f * y, 4);
      n = unit(n + V{.038f, .32f, .03f} * (q - .49f));
      V refl = sky(d - n * (2 * dot(d, n)));
      rgb = mix(rgb, refl, .28f + .43f * sq(1 - sat(dot(n, -d)))) *
            (.38f + .87f * q);
    } else if (m == 1 || m == 2 || m == 0 || m == 6 || m == 4) {
      float h = noise(31 * x, 41 * y);
      float pat = fb(m == 2 ? x * 7.1f : x * .796f, .838f * y, 4);
      float spot = fb(x * 3.5f, y * 4.7f, 3);
      float base = 1 - .424f * ramp(.67f, .016f, p.z + spot * .326f) *
                           sat(1.f - abs(n.z));
      rgb = rgb * (base * (.421f + .64f * pat + .26f * h + .284f * spot));
      n = unit(n + V{spot - .49f, h - .46f, pat - .5f} * .173f);
      if (m == 0)
        rgb = rgb * (.63f + .525f * pat + .323f * ramp(.61f, .77f, spot));
    } else if (m == 10 || m == 12)
      rgb = rgb * (.802f + .292f * noise(120 * x, 114 * y) +
                   .109f * noise(15 * x, 15 * y));
    V start = p + n * .0014f;
    V dir = unit(
        sun + V{pick(seed) - .5f, pick(seed + 1) - .5f, pick(seed + 2) - .5f} *
                  .0033f);
    float direct = clear(start, dir, 85) ? 1 : 0, nd = dot(n, dir);
    float angle = 6.283185f * pick(seed + 52), e = 2 * pick(seed + 16) - 1;
    V test = unit(n + V{cosf(angle) * sqrtf(1 - e * e),
                        sinf(angle) * sqrtf(1 - e * e), e});
    float occ = clear(start, test, .91f) ? 1 : .46f;
    float up = .475f + .46f * n.z, edge = sq(1 - sat(-dot(n, d)));
    V amb = mix(V{.131, .073, .043}, V{.269, .368, .521}, up) *
            (occ * (1 - .735f * night));
    float cloth = m == 10 || m == 12;
    V out = rgb * amb;
    float spec = m == 6 ? .173f : m == 14 ? .63f : m == 4 ? .11f : .021f;
    V side = m == 3 ? V{.421, .603, .121} * sat(-nd) : W * .0f;
    float rim = cloth ? .16f : m == 8 ? .082f : .031f;
    float h = powf(sat(dot(n, unit(dir - d))), m == 14 ? 142 : 30);
    out = out + key * strength *
                    (rgb * (W * sat(nd) + side) + W * (spec * h + rim * edge)) *
                    direct;
    if (origin > 0) {
      V delta = accent - p;
      float dist = len(delta);
      V l = unit(delta);
      float open = dist < .34f || clear(start, l, dist - .28f) ? 1 : 0;
      V ember = V{1, .381, .096} * origin;
      out = out + ember *
                      (rgb * (.037f * occ + sat(.144f + dot(l, n)) * open) +
                       W * (.061f * edge * open)) /
                      (.203f + dist * dist);
      float a0 = dot(accent - o, d);
      if (a0 > 0 && a0 < t + .33f) {
        V off = accent - o - d * a0;
        out = out + ember * (.071f * expf(-3.5f * dot(off, off)));
      }
    }
    if (m == 5)
      out = V{5, 1.42, .22} * (.63f + noise(27 * x, 28 * y));
    float range = max(t - .38f * len(aim - o), 0.f);
    float air = 1 - expf(-range * haze);
    V fog = mix(V{.318, .354, .402}, V{.073, .125, .213}, night);
    float glow = powf(sat(dot(d, sun)), 7);
    fog = mix(fog, V{1.19, .698, .268}, glow * (1 - night));
    return mix(out, fog, air) + key * (glow * .024f * (1 - night));
  }
};
extern "C" void expose(Vtx *v, Tri *f, int n, int m, float *c, int width,
                       int samples, unsigned char *out, unsigned short *ids) {
  Trace scene(v, f, n, m);
  Lens cam(c);
  scene.aim = {c[3], c[4], c[5]};
  scene.sun = unit({c[7], c[8], c[9]});
  scene.key = {c[10], c[11], c[12]};
  scene.strength = c[13];
  scene.night = c[14];
  scene.accent = {c[15], c[16], c[17]};
  scene.origin = c[18];
  scene.cloud = c[19];
  scene.haze = c[20];
  int height = width * 9 / 16;
#pragma omp parallel for schedule(dynamic, 6)
  for (int y = 0; y < height; y++)
    for (int x = 0; x < width; x++) {
      int k = y * width + x;
      V colour{};
      for (int i = 0; i < samples; i++)
        for (int j = 0; j < samples; j++) {
          unsigned seed = scramble(k * 38011u + (i * samples + j) * 7823u);
          float dx = (i + .22f + pick(seed + 14) * .56f) / samples;
          float dy = (j + .22f + pick(seed + 8) * .56f) / samples;
          int id = 0;
          colour = colour +
                   scene.shade(cam.eye,
                               cam.ray((x + dx - .5f * width) * 36 / width,
                                       (.5f * height - y - dy) * 36 / width),
                               id, seed);
          if (i == 0 && j == 0)
            ids[k] = id;
        }
      float d = sq(float(x) / width - .5f) + sq(float(y) / height - .5f);
      float grain = .011f * (pick(k * 16697u) - .5f);
      V col = colour * ((1 - .961f * d) * c[21] / (samples * samples));
      int h = k * 3;
      for (float l : {col.x, col.y, col.z}) {
        float a = (l * (2.51f * l + .03f)) / (l * (2.43f * l + .59f) + .14f);
        out[h++] =
            (unsigned char)(255 * sat(.036f + .96f * sqrtf(sat(a)) + grain) +
                            .5f);
      }
    }
}
