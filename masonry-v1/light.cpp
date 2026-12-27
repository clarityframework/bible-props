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
  int width, height;
  unsigned char *p;
  V pixel(int x, int y) {
    int i = 3 * (clamp(x, 0, width - 1) + clamp(y, 0, height - 1) * width);
    return V{float(p[i]), float(p[i + 1]), float(p[i + 2])} / 255.f;
  }
  V get(float u, float v) {
    float x = u * width - .5f, y = v * height - .5f;
    return mix(mix(pixel(x, y), pixel(x + 1, y), fract(x)),
               mix(pixel(x, y + 1), pixel(x + 1, y + 1), fract(x)), fract(y));
  }
} maps[12];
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
  rtcSetSceneFlags(scene, RTC_SCENE_FLAG_ROBUST);
  objects.clear();
}
extern "C" void texture(int index, int w, int h, unsigned char *p) { maps[index] = {w, h, p}; }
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
struct Sample {
  V p, n, c, d;
  float dist, ao, sky;
  int k;
};
void material(Sample &s, int k, float u, float v, V n, V T, V c, float sign) {
  float facing = dot(n, s.d);
  if (k == 0) {
    V a = maps[0].get(u, v);
    c = c * a * a;
    V b = maps[1].get(u, v) * 2.f - WHITE;
    V B = unit(cross(n, T));
    T = cross(B, n);
    n = unit(n * b.z + T * b.x + B * (sign * b.y));
  }
  if (facing > 0)
    n = n * (-1);
  s.n = n;
  s.c = c;
  s.k = k;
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
  ray.ray = {o.x, o.y, o.z, .001f, d.x, d.y, d.z, 0, 4900, ~0U, 0, 0};
  ray.hit.geomID = RTC_INVALID_GEOMETRY_ID;
  rtcIntersect1(scene, &ray);
  if (ray.hit.geomID == RTC_INVALID_GEOMETRY_ID) {
    s.k = -1;
    s.dist = 4900;
    return s;
  }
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
struct Light {
  V sun, solar, ambient, zenith, horizon;
  float exposure, haze, mode, cy, opening, soft;
};
V air(V d, Light &l) {
  float mu = sat(dot(d, l.sun)), up = sqrtf(sat(d.z * 1.63f));
  V a = mix(l.horizon, l.zenith, up);
  float g = 1 / (1 + 70 * (1 - mu));
  if (l.mode == 3) {
    float angle = length(d - l.sun);
    float moon = sat((.00536f - angle) * 2100.f);
    float albedo = .84f + .086f * cosf(1186 * d.x + sin(2007 * d.z)) + .071f * sinf(2086 * d.x - 1267 * d.z);
    a = a + V{.51f, .68f, .91f} * (moon * 4.84f * albedo + .053f / (1 + 180 * angle * angle));
  } else if (l.mode != 4)
    a = a + l.solar * (.38f * g + 1.5f * sq(sq(g)));
  float depth = sqrtf(.029f + sq(max(0.f, d.z)));
  float x = d.x / depth, y = d.y / depth;
  float filaments = .43f * sinf(1.7f * x + .7f * sinf(y * 2.1f)) + .29f * sinf(x * 3 + y * 5.f) +
                    .22f * sinf(x * 6.71f - y * 16) + .14f * cosf(x * 15 + y * 25) +
                    .06f * sinf(y * 42 + x * 41);
  if (l.mode == 4)
    return mix(a, V{.091f, .104f, .14f}, sat(.61f + .34f * filaments * sat(.14f + up * 3)));
  return mix(a, l.horizon, sat(filaments * 1.21f - .26f) * .26f * up);
}

V shade(Sample s, Light &l, int ns) {
  V n = s.n, c = s.c, p = s.p;
  if (s.k < 0) {
    float az = atan2f(s.d.y, s.d.x);
    float ridge = .013f + .006f * sinf(39 * az) + .004f * sinf(77 * az) + .0013f * sinf(210 * az);
    if (s.d.z > ridge)
      return air(s.d, l);
    if (s.d.z > -.016f)
      return V{.315f, .351f, .36f} * (.9f + .086f * sinf(41 * az + 27 * s.d.z));
    float u = -eye.z / s.d.z;
    p = eye + s.d * u;
    float x = p.x, y = p.y;
    auto sand = [](float x, float y) {
      int a = int(floor(x)), b = int(floor(y));
      x -= a;
      y -= b;
      unsigned k = hash32(a) ^ hash32(b * 173U + 291);
      float i = x * (3.f - 2 * x) * x, j = y * (3.f - 2 * y) * y;
      auto val = [](int u, int v) { return rnd(uint32_t(u) + uint32_t(v) * 13917); };
      return ((1 - i) * val(a, b) + i * val(a + 1, b)) * (1 - j) +
             j * ((1 - i) * val(a, b + 1) + i * val(a + 1, b + 1)) - .5f;
    };
    float dist = 1 / (1 + .4f * u);
    float grain = sand(390 * x, 380 * y), chip = sand(69 * x + grain, 71 * y + 3 * grain);
    float und = .95f + .32f * sand(x * 1.78f + chip * .33f, y * 1.9f + grain * .26f) +
                .22f * sand(18 * x + chip, 17 * y + grain);
    und += .26f * sand(x * .72f, y * .81f) + .15f * sand(4 * x + und, 4 * y);
    float grit = sand(27 * x + und, 32 * y + chip * .24f);
    if (grit > .28f)
      und *= .66f + grit * .43f;

    c = V{.288f, .218f, .153f} * (und * (.829f + (.2f * grain + .39f * chip) * dist + .24f * grit));
    n = unit(V{dist * .78f * grain, dist * .81f * chip, 1});
    if (u > 37) {
      float elev = .058f + .012f * sinf(21 * az) + .009f * cosf(45 * az);
      if (s.d.z > -elev)
        return mix(V{.278f, .231f, .174f}, V{.351f, .323f, .303f}, clamp((s.d.z + elev) * 13.f, 0.f, 1.f));
    }
    s.ao = .53f + .47f * sat(abs(y) / .21f);
    s.sky = .45f;
    s.dist = u;
  }
  bool inside = false;
  V d = unit(l.sun);
  float nd = sat(dot(n, d)), sh = 0;
  if (nd > 0)
    for (int i = 0; i < ns; i++) {
      float t = i * 2.39996f, k = l.soft * sqrtf((i + .4f) / ns);
      V ray = unit(d + V{cosf(t) * k, sinf(t) * k, .52f * k * sinf(2 * t)});
      if (clearpath(p + n * .0016f, ray, 2650))
        sh += 1.f / ns;
    }
  float noise = rnd(int(227 * p.x + 31 * p.z) + int(311 * p.y + 151 * p.z) * 591);
  float ao = s.ao, a = .195f + .52f * ao + .45f * s.sky;
  V col = c * (l.ambient * ((.65f + .41f * sat(n.z)) * a) +
               V{.18f, .12f, .076f} * (ao * (1 - n.z) * l.ambient.x));
  col = col + c * l.solar * (sh * nd * .795f);
  float haze = 1 - expf(-l.haze * max(0.f, s.dist - l.opening));
  return mix(col, l.horizon * (l.mode == 4 ? .31f : .439f), haze);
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
    r.ray = {p[i].x, p[i].y, p[i].z, .0001f, d[i].x, d[i].y, d[i].z, 0, 4900, ~0U, 0, 0};
    r.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene, &r);
    out[i] = r.ray.tfar;
  }
}
