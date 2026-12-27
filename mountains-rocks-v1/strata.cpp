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
struct Vertex {
  V p, n, t;
  float u, v, tint;
};
struct Patch {
  int offset, ny, nx, left, top, w, h;
};
float step(float a, float b, float z) { return curve(sat((z - a) / (b - a))); }
float fb(V p) {
  return noise(p) + .51f * noise(p * 2.061f) + .28f * noise(p * 4.76f) +
         .141f * noise(p * 10.63f);
}
V norm(float x, float y, float z) { return V{x, y, z}.unit(); }
struct Surface {
  V dye, normal;
};
Surface color(V p, V n, V t, int kind, int scale, int seed, float tint) {
  // All microstructure is evaluated on the material in space before flattening.
  bool far = scale == 4, ground = scale == 2;
  float freq = scale == 0   ? 5.5f
               : scale == 1 ? 1.f
               : scale == 2 ? .523f
               : scale == 3 ? .218f
                            : .00129f;
  V q = p * freq + V{.13f, .157f, .41f} * float(seed % 127);
  float fleck = noise(q * 109.46f), dust = noise(q * 214.31f),
        sand = noise(q * 357.8f);
  float a = fb(q * 2.332f), b = fb(q * 12.77f), c = fb(q * 41.132f);
  V grain = {noise(q * 151.f), noise(q * 129.4f), noise(q * 173.61f)};
  float band =
      q.z + .112f * q.x + .041f * q.y + a * .042f + b * .012f + c * .0049f;
  V dye;
  float crack = 0;
  float cell = abs(noise(q * 3.31f) + .25f * b + .068f * c);
  float weather = step(.16f, -.01f, cell);
  float sun = sat(n.dot(norm(-.41, -.68, .59)));
  float tilt = step(-.2f, .92f, n.z);
  float line = .0f, depth = 1;
  if (kind == 0) {
    float r = fb(V{q.x * 2, q.y * 2, band * 24});
    float inclusion = step(.57f, 1.f, b + .24f * c);
    line = step(.267f, .036f, fabsf(sinf(43 * band + .68f * r)));
    dye = mix({162, 123, 77}, {239, 222, 185},
              sat(.69f + .46f * a + .13f * r - .36f * inclusion));
    dye = dye * (1.f + .13f * r - .15f * line + .136f * noise(q * 27.f));
    crack = step(.074f, .009f, cell) * step(-.69f, .1f, b + c * .34f);
  } else if (kind == 1) {
    float pore = step(.44f, .63f, fleck + .366f * c);
    dye = mix({45, 39, 38}, {98, 102, 103}, sat(.426f + a * .496f + b * .19f));
    dye = mix(dye, {163, 134, 102},
              step(.47f, 1.1f, -b * .41f + a + .27f * tilt));
    dye = mix(dye, {26, 23, 26}, pore);
    dye = dye + white * (43 * step(.78f, .97f, dust));
    crack = step(.07f, .009f, cell);
    depth = 1.5f;
  } else if (kind == 2) {
    float crystal = step(.34f, .52f, c + .58f * fleck);
    dye = mix({122, 65, 53}, {223, 154, 112}, sat(.63f + .42f * a - .29f * b));
    dye = mix(dye, {233, 197, 172}, .54f * crystal);
    dye = mix(dye, {49, 32, 34}, .79f * step(.48f, .86f, dust - .44f * c));
    line = step(.045f, .015f, fabsf(noise(q * 2.74f) - .386f * b - .093f * c));
    dye = mix(dye, {255, 218, 164}, .39f * line);
    crack = step(.066f, .005f, cell) * step(-.31f, .128f, a);
  } else {
    float g = step(.37f, .65f, tilt + .46f * b + .282f * c);
    dye = mix({61, 60, 59}, {147, 140, 130}, sat(.592f + .41f * a + .254f * b));
    dye = mix(dye, {80, 101, 34},
              g * step(.13f, .91f, a + .49f * b + .22f * ground));
    line = step(.13f, .02f, fabsf(sinf(78 * band - 57 * q.x + 1.72f * b)));
    dye = dye * (1 - .16f * line);
    crack = step(.071f, .009f, cell);
  }
  if (far) {
    float vein = noise(q * 197.4f) * .092f + noise(q * 386) * .151f;
    dye = dye * (1.f + vein);
    if (kind == 0)
      dye = dye * (.95f + .116f * noise(V{q.x * 16, q.y * 16, q.z * 144}));
  }
  V paleo = dye;
  if (ground) {
    float road = abs(p.y + 2.17f - .34f * sinf(.51f * p.x));
    V till = kind == 1   ? V{107, 86, 69}
             : kind == 2 ? V{190, 129, 85}
                         : V{194, 156, 106};
    dye = mix(dye, till,
              step(1.17f, .19f, road + .106f * b) * (.64f + .209f * tilt));
    if (kind == 3)
      dye = mix(dye, V{96, 98, 46} * (1 + .41f * b),
                step(.62f, 1.03f, road + .14f * c) * step(.216f, .84f, n.z));
  }
  // Pigment changes on exposed and sheltered faces, independent of actual shot
  // lighting.
  float algae = step(.617f, 1.05f,
                     .65f * (1 - sun) + .525f * a + .29f * b + .193f * c +
                         .18f * weather);
  float moss = kind == 0 ? .275f : kind == 1 ? .46f : kind == 2 ? .164f : .72f;
  dye = mix(dye, V{71, 83, 33} * (1 + .233f * c + .29f * dust), moss * algae);
  dye = mix(dye, paleo + V{16, 9, 0}, .23f * sun);
  float snow = 0;
  if (kind == 3) {
    if (far) {
      float snowline = step(478.f, 693.f, p.z + 172 * a + 46 * c);
      snow = snowline * step(.16f, .71f, n.z + .311f * b + .10f * c);
      dye = mix(dye, {83, 101, 41},
                (1 - snowline) * tilt * sat(1.14f + a * .693f) *
                    step(700.f, 245.f, p.z));
    } else {
      snow = step(.791f, .941f, n.z + .106f * b + .073f * c) *
             step(.24f, .607f,
                  a * .39f + tilt * .437f + .13f * b + .197f * (!ground));
      if (ground)
        snow *= .24f;
    }
  }
  if (scale == 1) {
    crack *= .539f;
    dye = dye * (1 + .104f * noise(q * 436.f) + .071f * noise(q * 620.f));
  }
  dye = dye * ((1 + .154f * b + .109f * c + .144f * dust + .12f * sand -
                .065f * weather - .498f * crack) *
               tint);
  dye = mix(dye, V{231, 240, 248} * (1 + .051f * c + .077f * b), snow);
  V r = grain * .462f + V{b, c, fleck} * .197f +
        V{c, b, dust} * (crack * .56f + line * .45f);
  V bump = (n + r * (depth * (1 - .75f * snow))).unit();
  t = (t - n * t.dot(n)).unit();
  return {dye,
          V{bump.dot(t), bump.dot(n.cross(t)), max(.25f, bump.dot(n))}.unit()};
}
unsigned char code(float x) {
  return (unsigned char)clamp(x + .5f, 0.f, 255.f);
}
void store(V c, unsigned char *pix) {
  pix[0] = code(c.x);
  pix[1] = code(c.y);
  pix[2] = code(c.z);
}
} // namespace
extern "C" void bake(Vertex *v, Patch *patch, int count, int kind, int scale,
                     int seed, int width, unsigned char *rgb,
                     unsigned char *norm) {
// Four pixels of colour beyond each chart prevent sampling its neighbour.
#pragma omp parallel for schedule(dynamic, 2)
  for (int q = 0; q < count * 32; q++) {
    Patch a = patch[q / 32];
    for (int y = q % 32 - 4; y < a.h + 4; y += 32) {
      float yf = clamp(float(y) / (a.h - 1), 0.f, 1.f) * (a.ny - 1);
      int j = min(a.ny - 2, int(yf));
      for (int x = -4; x < a.w + 4; x++) {
        float xf = clamp(float(x) / (a.w - 1), 0.f, 1.f) * (a.nx - 1);
        int i = min(a.nx - 2, int(xf));
        float u = xf - i, w = yf - j;
        auto p = v + a.offset + j * a.nx + i;
        auto at = [&](V Vertex::*field) {
          if (u + w <= 1)
            return p[0].*field * (1 - u - w) + p[1].*field * u +
                   p[a.nx].*field * w;
          return p[a.nx + 1].*field * (u + w - 1) + p[a.nx].*field * (1 - u) +
                 p[1].*field * (1 - w);
        };
        Surface m = color(at(&Vertex::p), at(&Vertex::n).unit(), at(&Vertex::t),
                          kind, scale, seed, p->tint);
        int z = ((a.top + y) * width + (a.left + x)) * 3;
        store(m.dye, rgb + z);
        store((white + m.normal) * 127.5f, norm + z);
      }
    }
  }
}

namespace {
struct Face {
  int a, b, c;
};
struct Tex {
  const unsigned char *data;
  int w, h;
  V pixel(int i, int j) const {
    auto a = data + (j * w + i) * 3;
    return V{float(a[0]), float(a[1]), float(a[2])};
  }
  V read(float u, float v) const {
    float x = clamp(u * w - .5f, 0.f, w - 1.001f),
          y = clamp(v * h - .5f, 0.f, h - 1.001f);
    int i = x, j = y;
    return mix(mix(pixel(i, j), pixel(i + 1, j), x - i),
               mix(pixel(i, j + 1), pixel(i + 1, j + 1), x - i), y - j);
  }
};
struct Profile {
  V key, energy, air, high, low;
  float exposure;
};
struct Trace {
  RTCScene scene;
  const Vertex *vert;
  const Face *tris;
  Profile cfg;
  const Tex *tex;
  const float *pitch;
  float footprint;
  int count;
  V sky(V d) const {
    float z = max(.03f, d.z + .13f);
    V p = d * (1 / z);
    float n = fb(p * .83f + V{8, 0, 5}) + .32f * fb(p * 4.5f);
    V hue = mix(cfg.low, cfg.high, step(-.015f, .59f, d.z));
    float c = step(.173f, 1.07f, n) * step(-.13f, .22f, d.z);
    float g = sat(d.dot(cfg.key));
    return mix(hue, cfg.low * (1.2f + .33f * n), c) +
           cfg.energy * (.19f * powf(g, 6) + 1.12f * powf(g, 89));
  }
  float open(V p, V d, float near, float far) const {
    RTCRay a{};
    a.org_x = p.x;
    a.org_y = p.y;
    a.org_z = p.z;
    a.dir_x = d.x;
    a.dir_y = d.y;
    a.dir_z = d.z;
    a.tnear = near;
    a.tfar = far;
    a.mask = 1;
    rtcOccluded1(scene, &a);
    return a.tfar < 0 ? 0.f : 1.f;
  }
  V trace(V eye, V d) const {
    RTCRayHit r{};
    r.ray.org_x = eye.x;
    r.ray.org_y = eye.y;
    r.ray.org_z = eye.z;
    r.ray.dir_x = d.x;
    r.ray.dir_y = d.y;
    r.ray.dir_z = d.z;
    r.ray.tnear = .005f;
    r.ray.tfar = 8900;
    r.ray.mask = 1;
    r.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene, &r);
    if (r.hit.geomID == RTC_INVALID_GEOMETRY_ID)
      return sky(d);
    int i = r.hit.primID;
    auto f = tris[i];
    float u = r.hit.u, v = r.hit.v;
    Vertex a = vert[f.a], b = vert[f.b], c = vert[f.c];
    float dist = r.ray.tfar;
    V p = eye + d * dist;
    V n = (a.n * (1 - u - v) + b.n * u + c.n * v).unit();
    V face = (b.p - a.p).cross(c.p - a.p).unit();
    if (face.dot(d) > 0)
      face = face * (-1);
    if (n.dot(face) < 0)
      n = n * (-1);
    n = mix(n, face, .173f).unit();
    V t = (a.t * (1 - u - v) + b.t * u + c.t * v);
    t = (t - n * t.dot(n)).unit();
    V bit = n.cross(t);
    float x = a.u * (1 - u - v) + b.u * u + c.u * v,
          y = a.v * (1 - u - v) + b.v * u + c.v * v;
    const Tex *levels = tex + int(a.tint) * 12;
    float rate =
        footprint * dist * pitch[i] / sqrtf(max(.09f, abs(face.dot(d))));
    float m = clamp(log2f(max(.001f, rate)), 0.f, 4.999f);
    int l = int(m);
    V col = mix(levels[l].read(x, y), levels[l + 1].read(x, y), m - l) *
            (1 / 255.f);
    V bump = mix(levels[6 + l].read(x, y), levels[7 + l].read(x, y), m - l) *
                 (2 / 255.f) -
             white;
    V norm =
        (n * max(.15f, bump.z) + (t * bump.x + bit * bump.y) * .61f).unit();
    col = col * col * (col * .26f + white * .74f);
    float eps = max(.0000071f, dist * .000032f);
    V q = p + face * eps;
    float ao = 0, sun = 0;
    V h = cfg.key.cross(up).unit(), k = cfg.key.cross(h);
    for (int j = 0; j < count; j++) {
      float phi = j * 2.3999632f + .14f;
      float r = (j + .5f) / count, cs = cosf(phi) * sqrtf(r),
            sn = sinf(phi) * sqrtf(r);
      V axis = (cfg.key + (h * cs + k * sn) * .016f).unit();
      if (axis.dot(face) > 0)
        sun += open(q, axis, eps, 4600);
      V hemisphere = (n * sqrtf(1 - r) + t * cs + bit * sn);
      if (hemisphere.dot(face) > 0)
        ao += open(q, hemisphere, eps, max(.032f, min(215.f, dist * .276f)));
    }
    ao = ao / count;
    sun = sun / count;
    float diffuse = sat(norm.dot(cfg.key));
    float gleam = powf(sat(norm.dot((cfg.key - d).unit())), 19.f) * .017f;
    V direct =
        (col * (diffuse * sun) + white * (gleam * sun * diffuse)) * cfg.energy;
    V fill = cfg.air * (.741f + .259f * norm.z) * (.18f + .82f * ao);
    V bounce = cfg.energy * (.068f * (1 - norm.z) * (.23f + .77f * ao));
    V color = direct + col * (fill + bounce);
    float haze = 1 - expf(-.000311f * max(.0f, dist - 2) *
                          (1.52f - .73f * sat(p.z / 1290.f)));
    return mix(color, mix(cfg.high, cfg.low, .38f) * V{.64f, .817f, 1.15f},
               haze);
  }
};
float expose(float a) {
  a = max(0.f, a);
  float l = (a * (1.7f * a + .35f)) / (a * (1.74f * a + 1.019f) + .28f);
  return sqrtf(sat(l));
}
} // namespace
extern "C" int render(const Vertex *verts, int nv, const Face *tris, int nt,
                      const V *cam, const Profile *cfg, const Tex *tex,
                      const float *pitch, int w, int h, int rays, int aa,
                      unsigned char *out) {
  static auto dev = rtcNewDevice("threads=4");
  if (!dev)
    return 1;
  auto scene = rtcNewScene(dev);
  auto g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3,
                             verts, 0, sizeof(Vertex), nv);
  rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3,
                             tris, 0, sizeof(Face), nt);
  rtcCommitGeometry(g);
  rtcAttachGeometry(scene, g);
  rtcReleaseGeometry(g);
  rtcCommitScene(scene);
  if (rtcGetDeviceError(dev) != RTC_ERROR_NONE) {
    rtcReleaseScene(scene);
    return 2;
  }
  Trace a{scene, verts, tris, *cfg, tex, pitch, cam[2].len() / aa, rays};
#pragma omp parallel for schedule(dynamic, 3)
  for (int y = 0; y < h; y++)
    for (int x = 0; x < w; x++) {
      V rgb{};
      for (int j = 0; j < aa; j++)
        for (int i = 0; i < aa; i++) {
          V d = (cam[1] + cam[2] * (x + (i + .5f) / aa - .5f * w) +
                 cam[3] * (.5f * h - y - (j + .5f) / aa))
                    .unit();
          rgb = rgb + a.trace(cam[0], d);
        }
      float sx = (x + .5f) / w - .5f, sy = (y + .5f) / h - .5f;
      rgb = rgb * (cfg->exposure * (1 - .385f * sx * sx - .276f * sy * sy) /
                   (aa * aa));
      store({255 * expose(rgb.x), 255 * expose(rgb.y), 255 * expose(rgb.z)},
            out + (y * w + x) * 3);
    }
  rtcReleaseScene(scene);
  return 0;
}
extern "C" void wash(float *z, int w, int h, float m, float scale) {
  // Trace eight possible outlets and weight the cut by slope and catchment
  // area.
  vector<int> order(w * h);
  vector<float> flux(w * h), delta(w * h);
  for (int j = 0; j < w * h; j++)
    order[j] = j;
  for (int epoch = 0; epoch < 11; epoch++) {
    fill(flux.begin(), flux.end(), 1.f);
    fill(delta.begin(), delta.end(), 0.f);
    sort(order.begin(), order.end(),
         [&](int a, int b) { return z[a] == z[b] ? a < b : z[a] > z[b]; });
    for (int i : order) {
      if (i < w || i >= w * (h - 1) || i % w == 0 || i % w == w - 1)
        continue;
      float weight[8], total = .00001f, steep = 0, mean = 0;
      int offset[8] = {1, -w, -1, w, 1 - w, -w - 1, w - 1, w + 1};
      for (int j = 0; j < 8; j++) {
        float h = z[i] - z[i + offset[j]];
        mean += h;
        float s = max(.0f, h / m * (j < 4 ? 1.f : .707106f));
        weight[j] = s * s * s;
        total += weight[j];
        steep = max(steep, s);
      }
      for (int j = 0; j < 8; j++)
        flux[i + offset[j]] += .996f * flux[i] * weight[j] / total;
      float cut = min(.412f * m * steep, .171f * scale * powf(flux[i], .405f) *
                                             powf(steep, .814f));
      delta[i] = -.026f * mean - cut;
    }
    for (int i = 0; i < w * h; i++)
      z[i] += delta[i];
  }
}
