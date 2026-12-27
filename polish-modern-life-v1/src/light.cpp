// Linear RGB still renderer for portable glTF geometry. Embree 4, CPU, no
// filters.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <embree4/rtcore.h>
#include <vector>

using std::max;
using std::min;
using std::sqrt;
struct V {
  float x, y, z;
  V operator+(V b) const { return {x + b.x, y + b.y, z + b.z}; }
  V operator-(V b) const { return {x - b.x, y - b.y, z - b.z}; }
  V operator*(float b) const { return {x * b, y * b, z * b}; }
  V operator*(V b) const { return {x * b.x, y * b.y, z * b.z}; }
  float dot(V b) const { return x * b.x + y * b.y + z * b.z; }
  V cross(V b) const {
    return {y * b.z - z * b.y, z * b.x - x * b.z, x * b.y - y * b.x};
  }
  float len2() const { return dot(*this); }
  V unit() const { return *this * (1 / sqrt(max(1.e-22f, len2()))); }
};
struct Vertex {
  V p, n, t;
  float w, u, v;
  V color;
};
struct Triangle {
  unsigned a, b, c, m;
};
struct Light {
  V p;
  float power;
  V tint;
  float radius, indirect;
};
struct Tex {
  int n;
  unsigned char *data;
  V operator()(float x, float y) const {
    x = (x - floorf(x)) * n - .5f;
    y = (y - floorf(y)) * n - .5f;
    int a = floorf(x), b = floorf(y);
    x -= a;
    y -= b;
    int i = a < 0 ? n - 1 : a, j = b < 0 ? n - 1 : b;
    int I = a + 1 == n ? 0 : a + 1, J = b + 1 == n ? 0 : b + 1;
    auto read = [&](int u, int v) {
      auto p = data + (u + v * n) * 3;
      return V{float(p[0]), float(p[1]), float(p[2])};
    };
    return ((read(i, j) * (1 - x) + read(I, j) * x) * (1 - y) +
            (read(i, J) * (1 - x) + read(I, J) * x) * y) *
           (1.f / 255);
  }
};
struct Mat {
  int base, normal, tag;
  float rough, metal;
};
static std::vector<Tex> tex;
extern "C" void reset() { tex.clear(); }
static RTCDevice device = nullptr;
static RTCScene scene = nullptr;
static Vertex *verts;
static Triangle *tris;
static Mat *mats;
static Light *lights;
static int nlight;
extern "C" void texture(int n, unsigned char *data) {
  tex.push_back({n, data});
}
extern "C" void setup(int nv, Vertex *v, int nt, Triangle *t, Mat *m, int nl,
                      Light *ls) {
  if (!device)
    device = rtcNewDevice("threads=4");
  if (scene)
    rtcReleaseScene(scene);
  scene = rtcNewScene(device);
  verts = v;
  tris = t;
  mats = m;
  lights = ls;
  nlight = nl;
  auto geom = rtcNewGeometry(device, RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetSharedGeometryBuffer(geom, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3,
                             v, 0, sizeof(Vertex), nv);
  rtcSetSharedGeometryBuffer(geom, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3,
                             t, 0, sizeof(Triangle), nt);
  rtcCommitGeometry(geom);
  rtcAttachGeometry(scene, geom);
  rtcReleaseGeometry(geom);
  rtcCommitScene(scene);
}
static RTCRay ray(V p, V d, float limit) {
  return {p.x, p.y, p.z, .00015f, d.x, d.y, d.z, 0, limit, ~0u, 0, 0};
}
static bool clear(V p, V d, float limit) {
  RTCRay r = ray(p, d, limit);
  rtcOccluded1(scene, &r);
  return r.tfar >= 0;
}
extern "C" int visible(V *p, V *d, float limit) { return clear(*p, *d, limit); }
static float rng(unsigned &seed) {
  seed ^= seed << 13;
  seed ^= seed >> 17;
  seed ^= seed << 5;
  return (seed >> 8) * (1.f / 16777216.f);
}
static V randomBall(unsigned &s) {
  return {rng(s) - .5f, rng(s) - .5f, rng(s) - .5f};
}
static V linear(V c) { return c * c * (V{.77f, .77f, .77f} + c * .23f); }
struct Params {
  V eye, forward, right, up, sun, key, ambient, sky;
  float lamp, night, glow, exposure, fog, near;
};
static V sky(Params &l, V d) {
  float z = max(0.f, min(1.f, d.z));
  float horizon = expf(-z * 5);
  V pale = l.sky * V{1.21f, 1.07f, .92f};
  V blue = l.sky * V{.19f, .43f, .85f};
  V g = blue * (1 - horizon) + pale * horizon;
  if (l.night == 2.f)
    g = g + V{.88f, .201f, .043f} * horizon;
  return g + l.key * powf(max(0.f, d.dot(l.sun)), 38.f) * .84f;
}
static V shade(Params &l, V eye, V d, unsigned &seed, int ao, int depth,
               unsigned char &id) {
  RTCRayHit rh{};
  rh.ray = ray(eye, d, 550.f);
  if (depth == 0)
    rh.ray.tnear = l.near;
  rh.hit.geomID = RTC_INVALID_GEOMETRY_ID;
  rtcIntersect1(scene, &rh);
  if (rh.hit.geomID == RTC_INVALID_GEOMETRY_ID) {
    return sky(l, d);
  }
  auto &f = tris[rh.hit.primID];
  auto &a = verts[f.a];
  auto &b = verts[f.b];
  auto &c = verts[f.c];
  auto &m = mats[f.m];
  float B = rh.hit.u, C = rh.hit.v, A = 1 - B - C;
  V p = eye + d * rh.ray.tfar;
  V face = (b.p - a.p).cross(c.p - a.p).unit();
  if (face.dot(d) > 0)
    face = face * (-1.f);
  V n = (a.n * A + b.n * B + c.n * C).unit();
  V albedo = a.color * A + b.color * B + c.color * C;
  V emissive{};
  if (m.base >= 0) {
    float u = a.u * A + b.u * B + c.u * C, v = a.v * A + b.v * B + c.v * C;
    albedo = albedo * linear(tex[m.base](u, v));
    V t = a.t * A + b.t * B + c.t * C;
    t = (t - n * n.dot(t)).unit();
    V h = n.cross(t) * a.w;
    V bump = tex[m.normal](u, v) * 2.f - V{1, 1, 1};
    n = (n * bump.z + (t * bump.x + h * bump.y) * .89f).unit();
  }
  if (m.tag == 4)
    emissive = V{2.3f, 1.57f, .87f} * albedo * l.lamp;
  if (m.tag == 5)
    emissive = V{.27f, .67f, 1.52f} * l.night;
  if (m.tag == 3)
    emissive = albedo * l.sky * l.glow;
  if (m.tag == 11 || m.tag == 12)
    id = (unsigned char)m.tag;
  if (n.dot(face) < 0)
    n = n * (-1.f);
  if (n.dot(face) < .49f)
    n = (n + face * .73f).unit();
  if (m.tag == 14) {
    // A small dielectric lens. Thin-layer exit is offset past the rear cap.
    float cosine = max(.001f, -n.dot(d));
    float eta = .7502f;
    V bend = (d * eta +
              n * (eta * cosine - sqrt(1 - eta * eta * (1 - cosine * cosine))))
                 .unit();
    V refracted = sky(l, bend);
    if (depth < 6)
      refracted =
          shade(l, p + bend * .017f, bend, seed, max(1, ao / 2), depth + 1, id);
    V reflected = d - n * (2 * n.dot(d));
    float f = .022f + .934f * powf(1 - cosine, 5);
    float glint =
        powf(max(0.f, reflected.dot(V{.217f, .164f, .962f}.unit())), 71);
    return refracted * V{.918f, .986f, 1.f} * (1 - f) + sky(l, reflected) * f +
           V{.79f, .91f, 1.f} * (glint * 1.4f + .048f);
  }
  V origin = p + face * .00051f;
  // Stratified cosine hemisphere. Short-range contact and open-sky visibility
  // are measured separately so that indirect light can reach covered areas.
  V x = face.cross(fabs(face.z) > .8 ? V{0, 1, 0} : V{0, 0, 1}).unit();
  V y = face.cross(x);
  float contact = 0, openness = 0;
  float jitter = rng(seed), offset = 6.2831853f * rng(seed);
  for (int i = 0; i < ao; i++) {
    float r = (i + jitter) / ao;
    float phi = i * 2.3999632f + offset;
    V v = face * sqrt(1 - r) + (x * cosf(phi) + y * sinf(phi)) * sqrt(r);
    RTCRayHit probe{};
    probe.ray = ray(origin, v, 4.8f);
    probe.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene, &probe);
    float z = probe.ray.tfar;
    contact += z / (.145f + z);
    openness += max(0.f, v.z) * min(1.f, z * .20833f);
  }
  contact /= ao;
  openness /= ao;
  float bounce =
      (.52f + .59f * openness + .18f * max(0.f, n.z) + .112f * n.dot(l.sun));
  V diffuse = l.ambient * (max(.064f, bounce) * contact * contact);
  V spec{};
  float shine = .033f + .29f * m.metal;
  float specpow = 2.4f / (m.rough * m.rough);
  auto incoming = [&](V v, V radiance, float reach) {
    float nl = n.dot(v);
    if (nl <= 0 || face.dot(v) < -.045f || !clear(origin, v, reach))
      return;
    diffuse = diffuse + radiance * nl;
    float ndh = max(0.f, n.dot((v - d).unit()));
    float gloss = powf(ndh, specpow) * shine * (.125f * specpow + .25f);
    spec = spec + radiance * (gloss * nl);
  };
  if (l.key.x > 0)
    incoming((l.sun + randomBall(seed) * .009f).unit(), l.key, 65.f);
  for (int j = 0; j < nlight; j++) {
    auto &ls = lights[j];
    float energy = ls.power * l.lamp;
    V v = ls.p - p;
    if (energy < .0001f || v.len2() > 210)
      continue;
    float e = energy / (v.len2() + ls.radius * ls.radius);
    diffuse = diffuse + ls.tint * (e * ls.indirect * contact * contact);
    float dist = sqrt(v.len2());
    v = v + randomBall(seed) * ls.radius * .42f;
    incoming(v.unit(), ls.tint * e, max(.001f, dist - ls.radius * .25f));
  }
  V reflected = albedo * diffuse + spec + emissive;
  if (m.tag == 1 || m.tag == 2 || m.tag == 9 || m.tag == 10) {
    float edge = powf(max(0.f, 1 - fabsf(n.dot(d))), 3.f);
    float alpha = m.tag == 2 ? .514f + .32f * edge : .041f + .422f * edge;
    if (m.tag == 9)
      alpha = .108f + .48f * edge;
    if (m.tag == 10)
      alpha = min(.68f, .038f + albedo.y * .628f);
    V next = sky(l, d) * .45f;
    if (depth < 5)
      next = shade(l, p + d * .00072f, d, seed, max(2, ao / 2), depth + 1, id);
    if (m.tag == 1 || m.tag == 9)
      reflected = reflected + sky(l, d) * (.26f + .94f * edge);
    if (m.tag == 2 && l.night == 1)
      reflected = reflected + albedo * V{.131f, .161f, .225f};
    if (m.tag == 10)
      reflected = reflected + albedo * V{.172f, .197f, .259f};
    reflected = reflected * alpha + next * (1 - alpha);
  }
  if (m.tag == 8 || m.tag == 13) {
    V v = d - n * (2.f * n.dot(d));
    V incoming = sky(l, v);
    if (depth < 2)
      incoming = shade(l, origin, v, seed, ao, depth + 1, id);
    if (m.tag == 8)
      reflected = reflected * .048f;
    float f =
        m.tag == 8 ? .826f : .19f + .66f * powf(1.f - max(0.f, -d.dot(n)), 4);
    reflected = reflected * (1 - f) + incoming * f * V{.82f, .948f, 1.f};
  }
  if (l.fog > 0) {
    float dist = rh.ray.tfar;
    float valley = l.fog > .004f ? expf(-.0038f * (p.z + 8) * (p.z + 8)) : 0;
    float a =
        1.f - expf(-l.fog * max(0.f, dist - 12.f) * (1.f + valley * .42f));
    V haze = l.sky * (.87f - .32f * d.z);
    reflected = reflected * (1.f - a) + haze * a;
  }
  return reflected;
}
extern "C" void render(int w, int h, Params *params, int samples, int ao,
                       V *out, unsigned char *ids) {
  auto &l = *params;
#pragma omp parallel for schedule(dynamic, 2) num_threads(4)
  for (int j = 0; j < h; j++) {
    for (int i = 0; i < w; i++) {
      unsigned seed = (j * w + i + 1357u) * 2654435761u;
      V sum{};
      for (int k = 0; k < samples; k++) {
        float u = (k + rng(seed)) / samples,
              v = fmodf(k * .618033989f + .25f + rng(seed) * .32f, 1.f);
        V d = (l.forward + l.right * ((i + u - w * .5f) / w) +
               l.up * ((h * .5f - j - v) / w))
                  .unit();
        unsigned char id = 0;
        sum = sum + shade(l, l.eye, d, seed, ao, 0, id);
        if (k == 0)
          ids[i + w * j] = id;
      }
      out[i + w * j] = sum * (l.exposure / samples);
    }
  }
}

extern "C" float floorHeight(V *p) {
  RTCRayHit r{};
  r.ray = ray(*p, {0, 0, -1}, .55f);
  r.hit.geomID = RTC_INVALID_GEOMETRY_ID;
  rtcIntersect1(scene, &r);
  return r.hit.geomID == RTC_INVALID_GEOMETRY_ID ? -999.f : p->z - r.ray.tfar;
}

extern "C" void rangeQuery(int count, V *origins, V *directions,
                           float *distance, int *triangle) {
  for (int i = 0; i < count; i++) {
    RTCRayHit r{};
    r.ray = ray(origins[i], directions[i], 500.f);
    r.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene, &r);
    distance[i] = r.ray.tfar;
    triangle[i] =
        r.hit.geomID == RTC_INVALID_GEOMETRY_ID ? -1 : int(r.hit.primID);
  }
}
