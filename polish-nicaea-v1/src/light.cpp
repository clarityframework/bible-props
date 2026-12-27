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
  int n;
  unsigned char *p;
  V pixel(int x, int y) {
    int i = 3 * ((x % n) + (y % n) * n);
    return V{float(p[i]), float(p[i + 1]), float(p[i + 2])} / 255.f;
  }
  V get(float u, float v) {
    float x = fract(u) * n + n - .5f, y = fract(v) * n + n - .5f;
    return mix(mix(pixel(x, y), pixel(x + 1, y), fract(x)),
               mix(pixel(x, y + 1), pixel(x + 1, y + 1), fract(x)), fract(y));
  }
} maps[22];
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
  objects.clear();
}
extern "C" void texture(int index, int n, unsigned char *p) { maps[index] = {n, p}; }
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
int pass = 1, place = 0;
extern "C" void revision(int i, int j) {
  pass = i;
  place = j;
}
struct Sample {
  V p, n, c, d;
  float dist, ao, sky;
  int k, object;
};
void material(Sample &s, int k, float u, float v, V n, V T, V c, float sign) {
  float facing = dot(n, s.d);
  if (k < 4 || k >= 17) {
    int atlas = k >= 17 ? k - 13 : k;
    V a = maps[atlas * 2].get(u, v);
    if (k == 2) {
      float scale = sat((s.dist - 2.f) / 33.f);
      a = mix(a, V{.6235f, .4863f, .3412f}, .315f + .66f * scale);
    }
    c = c * a * a;
    V b = maps[atlas * 2 + 1].get(u, v) * 2.f - WHITE;
    if (k == 2)
      b = mix(V{0, 0, 1}, b, .43f / (1.f + s.dist * .11f));
    V B = unit(cross(n, T));
    T = cross(B, n);
    n = unit(n * b.z + T * b.x + B * (sign * b.y));
  }
  if (k == 8 || k == 11) {
    V p = s.p;
    float i = p.z * 4.67f + .23f * p.y;
    n = unit(n + V{.006f * cosf(7 * i), .013f * sinf(p.x * 5 - p.y * 4 + p.z),
                   .014f * sinf(i * .41f + 5 * p.x)});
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
  s.object = int(ray.hit.geomID);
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
extern "C" void counts(int *out) {
  for (auto &h : buf)
    if (h.k >= 0)
      ++out[h.object];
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
    float albedo =
        .84f + .086f * cosf(1186 * d.x + sin(2007 * d.z)) + .071f * sinf(2086 * d.x - 1267 * d.z);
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

vector<V> lantern;
bool room = false;
extern "C" void gallery(int q) { room = q; }
extern "C" void lamps(int n, V *p) { lantern.assign(p, p + n); }
V shade(Sample s, Light &l, int ns) {
  V n = s.n, c = s.c, p = s.p;
  if (s.k < 0)
    return air(s.d, l);
  bool inside = room;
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
  if (s.k == 4 || s.k == 0 || s.k == 1) {
    float grit = .88f + .15f * noise +
                 .084f * sinf(24 * p.x + 17 * p.y + 44 * p.z) * sinf(29 * p.x + 27 * p.y - 13 * p.z);
    c = c * (grit + .095f);
  }
  if (s.k == 9 || s.k == 10)
    a *= .868f + .297f * noise;
  if (s.k == 9) {
    float grain = sin(121 * p.z + 3 * sinf(9 * p.x + 7 * p.y) + 5 * sin(3 * p.z));
    c = c * (.862f + .13f * grain + .06f * sinf(324 * p.z + 31 * p.x + 27 * p.y));
  }
  if (room) {
    a *= .39f + .64f * sat(s.sky * 3.f);
  }
  if (s.k == 9 && room)
    c = c * 1.21f;
  V col = c * (l.ambient * ((.65f + .41f * sat(n.z)) * a) +
               V{.18f, .12f, .076f} * (ao * (1 - n.z) * l.ambient.x));
  if (pass >= 2 && room) {
    V window = place == 1 ? V{.181f, .297f, .599f} : V{.274f, .322f, .421f};
    col = col + c * window * ((.146f + .891f * sat(dot(n, unit(V{-1, -.21f, .57f})))) * ao);
    if (s.k == 13)
      col = col + window * (.092f * powf(1.f - sat(-dot(n, s.d)), 3.f) * ao);
  }
  col = col + c * l.solar * (sh * nd * .805f);
  if (room && l.mode != 3) {
    float cold = l.mode == 1 ? .157f : (l.mode == 0 ? .091f : .045f);
    V bounce = V{.069f + cold, .042f + .81f * cold, .018f + .61f * cold} *
               (.31f + .88f * ao + .42f * sat(dot(n, l.sun)));
    col = col + c * (bounce + V{.054f, .036f, .02f} * sat(n.z));
  }
  if (l.mode == 3 || room) {
    for (V w : lantern) {
      V d = w - p;
      float r = length(d);
      if (r < 12) {
        V to = unit(d);
        float direct = sat(dot(n, to));
        float open = (r < .18f || (pass >= 3 && place == 1 && s.k == 22) ||
                      clearpath(p + n * .002f, to, max(.001f, r - .12f)))
                         ? 1.f
                         : .07f;
        float a = (.165f + direct * open) * (l.mode == 3 ? 1.681f : .44f) / (.23f + r * r);
        col = col + c * V{1.15f, .513f, .139f} * (a * (.48f + .52f * ao));
      }
    }
  }
  if (pass >= 3 && place == 1) {
    if (s.k == 0 || s.k == 9 || s.k == 4) {
      V glint = unit(unit(lantern[0] - p) - s.d);
      col = col + V{.234f, .129f, .062f} *
                      (powf(sat(dot(glint, n)), 41.f) * ao / (.339f + sq(length(lantern[0] - p))));
    }
    if (s.k == 13 || s.k == 4 || s.k == 14) {
      V soft = unit(V{.02f, .44f, .82f} - p);
      col = col + c * V{.536f, .239f, .116f} * (ao * sat(dot(n, soft)));
    }
    if (s.k == 22)
      col = col * .61f;
  }
  if (pass >= 3 && place == 0) {
    float rim = powf(1 - sat(-dot(n, s.d)), 2.62f);
    if (s.k == 13 || s.k == 14)
      col = col + V{.118f, .114f, .109f} * (rim * ao * sat(n.z + .425f));
    if (s.k == 13)
      col = col * (.88f + .17f * sat(n.z) + .046f * noise);
    if (s.k == 9)
      col = col * (.8f + .27f * sat(n.z));
  }
  if (pass >= 3 && place == 2 && s.k == 2)
    col = col * V{.663f, .707f, .825f};
  if (s.k == 15) {
    n = unit(n + V{(.019f * sinf(6 * p.x + 7 * p.y + 4 * sinf(2 * p.y) + 2 * cosf(4 * p.x)) +
                    .014f * cosf(13 * p.x - 3 * p.y)),
                   .041f * cosf(16 * p.y + 3 * p.x + 2 * sinf(4 * p.x - 2 * p.y) + sinf(p.x + 12 * p.y)),
                   0});
    if (pass >= 2) {
      float t = 6.41f * p.x + 3.72f * p.y + sin(2.2f * p.y) + .35f * sin(9.32f * p.x - 12.32f * p.y);
      float width = sat(15.f / s.dist);
      n = unit(s.n +
               V{.0135f * sin(t) + .008f * cos(t * 2.72f + 2.7f * p.y) * width,
                 .019f * cos(.933f * t - 12.3f * p.y) + .016f * sin(21.27f * p.y - 3.82f * p.x) * width,
                 0});
      col = mix(col, V{.061f, .171f, .196f} * (.31f + .65f * sh), .81f);
    }
    if (pass >= 3) {
      float ch = sat(.245f + .54f * (1 + cosf(.7132f * p.x - 1.564f * p.y + cos(p.y * .774f))));
      V ripple = V{.019f * sin(25.36f * p.x + 6.73f * p.y + sin(7.12f * p.y)),
                   .021f * cos(14.59f * p.y - 13.18f * p.x + cos(2.35f * p.x)), 0};
      n = unit(s.n + (n - s.n + ripple * sat(17.f / s.dist)) * (ch * sat(29.f / s.dist)));
    }
    V refl = unit(s.d - n * (2 * dot(s.d, n)));
    Sample q = trace(p + n * .002f, refl, 5, 0, inside);
    V sky = air(refl, l);
    float spec = powf(sat(dot(refl, d)), 52.f);
    V env = (q.k < 0 || q.k == 15)
                ? sky
                : mix(q.c * (l.ambient + l.solar * (.76f * sat(dot(q.n, d)))), sky, sat(q.dist * .00077f));
    float f = .137f + .72f * powf(1.f - sat(-dot(n, s.d)), 3.f);
    if (pass >= 2)
      f = .072f + .764f * powf(1.f - sat(-dot(n, s.d)), 4.2f);
    if (pass >= 3) {
      env = mix(env, sky, .146f);
      spec = powf(sat(dot(refl, d)), 211.f) * 1.57f;
      col = col * V{.527f, .687f, .754f};
    }
    col = mix(col, env, f) + l.solar * (spec * .379f * sh);
  }
  if (s.k == 12 && l.mode == 3)
    return V{3.41f, 1.328f, .379f};
  if (s.k == 6)
    return mix(V{9.4f, 3.44f, .72f}, l.horizon, 1 - expf(-l.haze * s.dist));
  if (s.k == 8 || s.k == 11) {
    V out = unit(s.d - n * (2 * dot(s.d, n)));
    Sample q = trace(p + n * .0018f, out, 1, 0, inside);
    V mirror;
    if (q.k < 0)
      mirror = air(out, l) * 1.25f;
    else {
      float occ = clearpath(q.p + q.n * .002f, d, 1040) ? 1 : .16f;
      mirror = q.c * (l.ambient * .75f + l.solar * (sat(dot(q.n, d)) * occ * .71f));
      if (inside)
        mirror = mirror + q.c * V{.361f, .391f, .394f};
      if (q.k == 6)
        mirror = V{4, 1.2f, .31f};
      if (inside && s.k == 11)
        mirror = mirror * .57f;
    }
    float spec = powf(sat(dot(out, d)), 87) * 12 + powf(sat(dot(out, d)), 14) * 1.54f;
    col = col * .334f + c * (mirror * (s.k == 8 ? 0.72f : .8f) + l.solar * (spec * sh));
    if (s.k == 8)
      col = col * V{.89f, .71f, .62f};
    if (inside)
      col = col + c * V{.633f, .525f, .349f} * powf(sat(dot(out, unit(V{.89f, -.398f, .07f}))), 9);
  }
  float haze = 1 - expf(-l.haze * max(0.f, s.dist - l.opening));
  return mix(col, l.horizon * (l.mode == 4 ? .31f : .439f), haze);
}
// Integrate through the four translucent plumes, clipped to the nearest solid.
struct Cloud {
  V centre;
  float radius, weight;
};
vector<Cloud> smoke;
extern "C" void plumes(int n, V *origins) {
  smoke.clear();
  for (int i = 0; i < n; i++)
    for (int j = 0; j < 23; j++) {
      float t = (j + .5f) / 23;
      V q = origins[i] + V{-3.85f * t * t + .144f * sinf(17 * t + i), .463f * t + .078f * cosf(25 * t),
                           .187f + t * 10.668f};
      smoke.push_back({q, .68f + 3.337f * t, .665f * sq(1 - t) * (.68f + .385f * sinf(t * 38 + i))});
    }
}
V atmosphere(Sample s, Light &l, V c) {
  if (l.mode != 4)
    return c;
  float q = 0;
  for (size_t i = 0; i < smoke.size(); i += 23) {
    V m = smoke[i + 10].centre - eye;
    float u = dot(s.d, m);
    if (u < -10 || u > s.dist + 10 || length(m - s.d * u) > 10.87f)
      continue;
    for (int j = 0; j < 23; j++) {
      const Cloud &r = smoke[i + j];
      V v = r.centre - eye;
      float t = dot(s.d, v);
      if (t < 0 || t > s.dist)
        continue;
      V p = v - s.d * t;
      float rho = sat(1 - dot(p, p) / sq(r.radius));
      if (rho > 0)
        q += rho * rho * r.weight * (.78f + .222f * cosf(56 * p.x + 24 * p.z + sinf(71 * p.y)));
    }
  }
  return mix(c, l.ambient * .41f + l.solar * .062f, 1 - expf(-q));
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
        col = col + atmosphere(buf[id * AA + k], *l, shade(buf[id * AA + k], *l, shadows));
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

// The audit uses the same acceleration structure and instance mesh order
// as rendering. A miss is never treated as occluded ground.
extern "C" void identify(int n, V *p, V *d, float *out, int *id) {
#pragma omp parallel for schedule(static)
  for (int i = 0; i < n; i++) {
    RTCRayHit r = {};
    r.ray = {p[i].x, p[i].y, p[i].z, .0001f, d[i].x, d[i].y, d[i].z, 0, 4900, ~0U, 0, 0};
    r.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene, &r);
    out[i] = r.ray.tfar;
    id[i] = r.hit.geomID == RTC_INVALID_GEOMETRY_ID ? -1 : int(r.hit.geomID);
  }
}
