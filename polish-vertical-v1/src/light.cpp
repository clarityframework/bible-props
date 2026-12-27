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
  if (k == 5)
    rtcSetGeometryMask(mesh, 2);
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
int pass;
extern "C" void pose(int i) {
  auto m = rtcGetGeometry(scene, i);
  rtcUpdateGeometryBuffer(m, RTC_BUFFER_TYPE_VERTEX, 0);
  rtcCommitGeometry(m);
  rtcCommitScene(scene);
}
float tm, openY;
// Sunlight entering the chamber. Integrate up to the visible stone or cloth.
// Two planes bound the reveal and a moving circular occluder blocks the ray.
float column(V o, V d, float t) {
  if (d.x <= .02f)
    return 0;
  float far = min(t, (-.50f - o.x) / d.x);
  V a = sun / sun.x;
  V q = o - a * o.x, b = (d - a * d.x) * (far / 12);
  float sum = 0;
  q = q + b * .5f;
  for (int i = 0; i < 12; i++, q = q + b) {
    float r = sq(q.y + openY) + sq(q.z - .65f);
    float in = ease((.326f - max(abs(q.y), abs(q.y - a.y * .5f))) * 31);
    in *= ease((1.267f - q.z) * 29) * ease((q.z - a.z * .5f) * 29);
    sum += in * ease((r - .548f) * 31);
  }
  return sum * far / 12;
}

V air(V d) {
  if (world == 2)
    return V{};
  float h = sat(d.z);
  float cloud = fBm(d.x * 4 + 3 * d.z, d.z * 9 + 2 * d.y);
  if (world == 0) {
    float hot = powf(sat(dot(d, sun)), 62);
    V c = mix({1.35, .89, .42}, {.15, .37, .58}, sat(2 * h));
    if (pass >= 2) {
      V horizon = mix(V{1.17, .75, .38}, V{.137, .26, .42}, ease(1.98f * h));
      return mix(horizon, V{1.52, .91, .41}, sat(cloud * 2.9f - 1.09f)) +
             V{2.4, 1.4, .46} * hot;
    }
    return mix(c, V{1.23, .88, .57}, sat(cloud * 2 - .86f)) +
           V{5, 2.6, .9} * hot;
  }
  float w = fBm(5 * d.x + cloud, 13 * d.z + cloud * 2);
  float h1 = sat((w + .53f * cloud - .4f) * 1.52f);
  V c = mix(V{.56, .604, .62}, V{.075, .158, .218}, sat(h * 2.1));
  float l = powf(sat(dot(d, sun)), 46);
  if (pass >= 2) {
    c = mix(V{.59, .59, .48}, V{.048, .069, .088}, ease(h * 1.88f));
    float cover =
        fBm(d.x * 6 + .85f * w, d.z * 21 + cloud * 1.45f + d.x * 1.56f);
    h1 = ease((h1 + .59f * cover - .35f) * 1.3f);
    if (pass >= 3) {
      float high = fBm(d.x * 15 + 4.f * cover, d.z * 49 + 4 * cloud);
      float low = fBm(d.x * 4 + cloud * 2, d.z * 5 + 1.9f * cover);
      h1 = sat(h1 * .59f + low * .35f + high * .37f - .20f);
      c = c * V{1.05f, .96f, .91f} * (1.17f - .63f * low);
    }
    return mix(c, V{.028, .048, .068}, h1 * .88f) +
           V{1.43, .86, .42} * l * (1.f - h1);
  }
  return mix(c, V{.045, .078, .115}, h1 * .95f) +
         V{1.1, .78, .44} * (l * (1 - h1));
}
V shade(V o, V d, int seed, int bounce = 0) {
  RTCRayHit rh{};
  rh.ray = ray(o, d);
  rh.hit.geomID = RTC_INVALID_GEOMETRY_ID;
  rtcIntersect1(scene, &rh);
  auto hit = rh.hit;
  if (hit.geomID == RTC_INVALID_GEOMETRY_ID)
    return air(d);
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
  if (q.k == 1 && !bounce) {
    float chop = fBm(1.73f * x + z, 2.49f * y - z) - .49f;
    float w2 = fBm(x * .56f + 17, 1.5f * y + z) - .5f;
    n = unit(n + V{.32f * w2, .45f * chop, .0f});
    V ray = d - n * (2 * dot(n, d));
    V reflect = shade(p + n * .006f, ray, seed, 1);
    float fresnel = powf(1 - sat(-dot(d, n)), 4);
    float foam = sat((z + chop * 3.2f - 1.59f) * 1.8f);
    if (pass >= 1) {
      float edge = fBm(x * 2.23f + .62f * chop, y * 3.42f + z);
      float fall = sat(.17f + .47f * z - .53f * d.y * n.z);
      foam = sat((z * 1.17f + 2.3f * chop - 2.52f) * 1.37f) *
             sat(3.6f * edge - 1.08f);
      foam = max(foam, sat((edge - .677f) * 5.f) * fall);
    }
    V water = mix(V{.004f, .027f, .045f}, V{.038f, .22f, .23f},
                  sat(.41f + .19f * z + w2));
    if (pass >= 2) {
      float splay =
          fBm(x * 3.7f - 1.3f * w2, y * 9.f + .61f * chop + z * 3.41f);
      float foamLight = sat((splay + chop * .41f - .46f) * 4.2f);
      foam = sat(foam * (.65f + foamLight * .47f) +
                 foamLight * sat(z * .28f - .19f) * .4f);
      V sea = water * V{.51f, .39f, .42f} +
              V{.008, .096, .093} * sat(.32f * z + n.z * .35f + chop * .31f);
      V surf = mix(sea, reflect, .13f + .64f * fresnel);
      if (pass >= 3) {
        float b = fBm(.6f * x - .21f * y, 1.1f * z + .17f * y + 4.f * w2);
        float foamDetail =
            fBm(11.f * x + 3.2f * splay, 9.f * y + 3.6f * z + b * 2.3f);
        surf = surf * V{.73f, .78f, .91f} * (.71f + .55f * b) +
               V{.32, .31, .21} * (sq(fresnel) * sat(2.7f * foamDetail - .81f));
        foam = sat(foam * (.71f + .53f * b) * (.66f + .81f * foamDetail) +
                   sat((foamDetail + .23f * chop - .734f) * 5.8f) * .71f);
      }
      return mix(surf,
                 V{.85, .85, .78} * (.53f + .29f * n.z + .24f * foamLight),
                 foam);
    }
    if (pass >= 1)
      water = water * V{.67f, .59f, .76f};
    return mix(mix(water, reflect, .12f + .47f * fresnel),
               V{.72, .79, .78} * (.68f + .56f * w2 + .27f * n.z), foam);
  }
  if (q.k == 2) {
    float vein = fBm(x * 16 + y * 9, 12 * z + 6 * x);
    float grain = field(336 * x + 245 * y, 433 * z - 71 * x);
    base = base * (.65f + .43f * vein + grain * .24f);
  }
  if (q.k == 3)
    base = base * (.81f + .4f * field(x * 275 + 177 * y, z * 329));
  if (q.k == 4)
    base = base * (.72f + .64f * fBm(x * 2 + 19 * y, 88 * z - x * 2));
  if (world == 2) {
    if (q.k == 5) {
      float tip = sat((z - sun.z + .026f) * 16);
      if (pass >= 3) {
        float core = sat(1.22f - 3.24f * abs(tip - .54f));
        return mix(V{1.62f, .47f, .07f}, V{4.61f, 2.89f, 1.47f}, core) +
               V{.04f, .116f, .57f} * ease((.24f - tip) * 6);
      }
      return mix(V{2.43f, 1.61f, .71f}, V{1.35f, .35f, .01f}, sq(tip));
    }
    V l = sun - p;
    float rr = dot(l, l);
    V aim = unit(l);
    float energy =
        .214f *
        (.91f + .05f * sinf(tm * 6.9f) + .04f * sinf(tm * 3.8f + .72f)) /
        (.014f + rr);
    float lit = sat(dot(n, aim));
    if (lit > 0 && pass >= 3) {
      float occ = 0;
      float norm = length(l);
      // A vertical light source. Stratification along the wick keeps shadows
      // steady.
      for (int j = 0; j < 3; j++) {
        V light = l + V{.004f * s.x, .004f * s.y,
                        .012f * (j - 1) + .014f * (s.z - .3f)};
        occ += block(h, unit(light), norm - .032f) ? 1.f : 0.f;
      }
      float wax =
          (q.k == 4 || q.k == 6 || q.k == 8) ? ease((.42f - norm) * 5) : 0;
      lit *= 1 - occ / 3 * (1 - .42f * wax);
    } else if (lit > 0 && block(h, unit(l + s * .026f), length(l) - .044f))
      lit = 0;
    float spec = powf(sat(dot(n, unit(aim - d))), 49.f);
    V illum = V{1, .485, .17} * (lit * energy);
    V c = base * (illum + V{.142, .058, .021} * min(2.f, energy));
    if (q.k == 6)
      c = c + V{.66f, .48f, .125f} * (energy * spec * (.3f + lit));
    if (pass >= 1) {
      V delta = sun - o;
      float norm = dot(d, delta);
      float dist = length(delta - d * norm);
      float glow = .32f * expf(-23 * dist) + .055f * expf(-4 * dist);
      if (norm > 0 && norm < t + .04f)
        c = c + V{1, .42, .084} * glow;
      if (q.k == 3)
        c = c * 1.84f;
      if (q.k == 6)
        c = c * .48f;
    }
    if (pass >= 2) {
      if (q.k == 4) {
        float ring =
            fBm(1.65f * x + y * 2, 43 * y + 62 * z + 1.7f * fBm(x * 4, y * 7));
        c = c * V{1.f, 1.15f, 1.23f} * (.71f + .61f * ring) +
            base * V{.026f, .017f, .009f};
      }
      if (q.k == 8) {
        float heat = sat(1.f - (sun.z - z) * 7.4f);
        c = c * (.66f + .99f * lit) + V{.495f, .24f, .06f} * (heat * heat);
      }
      if (q.k == 3 || q.k == 9)
        c = c * V{.75f, .92f, 1.17f} +
            V{.026, .014, .006} * (1 + dot(n, d)) * sat(1.f - rr * .76f);
    }
    if (pass >= 3) {
      if (q.k == 10 || q.k == 11) {
        float rim = .75f + .24f * sq(cosf(z * 1480.f)) +
                    .068f * field(x * 181, y * 230);
        c = c * V{.97f, 1.15f, 1.47f} * (n.z > .4f ? 1.12f : rim);
        if (q.k == 10)
          c = c + V{.034, .017, .01} * (1 - sat(base.x * 3));
      }
      if (q.k == 6)
        c = c + V{.174, .081, .012} * (powf(sat(dot(unit(aim - d), n)), 19.f) *
                                       sat(energy) * lit);
      if (q.k == 8)
        c = c * V{.97f, 1.16f, 1.53f} *
            (.77f + .46f * sat(1.f + dot(n, d)) + .26f * lit);
      if (q.k == 9)
        c = c * V{.65f, .72f, .77f} * (.73f + .55f * sat(n.z + .48f)) +
            base * V{.021, .013, .01} * sq(1 + dot(n, d));
      if (q.k == 3)
        c = c * V{.66f, .78f, .94f} * (.61f + .68f * sat(.71f + n.z));
      if (q.k == 4)
        c = c * V{.91f, 1.04f, 1.14f} *
            (.89f + .21f * field(x * 12, y * 140 + z * 135));
      c = c + V{.0022f, .0021f, .0022f} * sat(energy * .83f);
    }
    return c;
  }
  float direct = sat(dot(n, sun));
  if (direct > 0 &&
      block(h, unit(sun + s * ((pass >= 2 && world == 0) ? .004f : .014f)),
            2000))
    direct = 0;
  V axis = unit(cross(n, abs(n.z) > .8f ? V{1, 0, 0} : V{0, 0, 1}));
  V dir = axis * s.x + cross(n, axis) * s.y + n * s.z;
  float ao = block(h, dir, .38f) ? (pass ? .76f : .28f) : 1.f;
  V color;
  if (world == 0) {
    V ambient = x < -.4f ? V{.106, .094, .086} : V{.37, .376, .42};
    float hot = powf(sat(dot(d, sun)), 118);
    color = base * (ambient * ao + V{3.4, 2, .97} * direct);
    color = color + V{.44, .27, .085} * (hot * sat((t - 1.f) * .66f)) *
                        (pass ? .1f : 1.f);
    if (pass >= 1) {
      if (x < -.4f)
        color = color * V{.51f, .58f, .67f};
      if (q.k == 3 && x > 1)
        color = color * .61f;
      if (q.k == 3 && x < 0) {
        float grazed = sat(dot(n, unit(V{1, -.36f, .31f})));
        color = color * V{2.68f, 2.44f, 2.07f} * (.66f + 1.64f * grazed);
      }
    }
    if (pass >= 2) {
      float spread = column(o, d, t);
      if (x < -.48f) {
        float bounce =
            sat(1.5f - 1.09f * abs(y) - .67f * z - .38f * abs(x + .5f));
        color =
            color * V{.57f, .68f, .78f} + base * V{.122, .063, .023} * bounce *
                                              (.2f + .8f * sat(openY - .36f));
        if (q.k == 3) {
          V toward = unit(V{0, 0, .94f} - p);
          float facet = powf(sat(dot(n, toward)), 2);
          color = color * V{1.3f, 1.48f, 1.7f} +
                  base * V{.7, .55, .33} * facet * sat(openY - .36f);
        }
      }
      if (pass >= 3) {
        if (x < -.41f) {
          float pores = fBm(x * 47 + y * 49, 32 * z - 21 * x);
          float glint = sat((pores - .577f) * 4.8f);
          if (q.k == 2)
            color = color * (.73f + .48f * pores + .18f * glint) *
                    V{.81f, .95f, 1.07f};
          if (q.k == 3) {
            float thread = field(y * 540 + x * 312, z * 562 + 8 * x);
            color =
                color *
                (.58f + .23f * thread + .41f * sat(.56f - n.y + .59f * n.x)) *
                V{.92f, 1.046f, 1.28f};
          }
        } else {
          if (q.k == 9)
            color = color * V{.42f, .53f, .57f};
          if (q.k == 2)
            color = color * V{.84f, .82f, .87f};
          if (q.k == 3)
            color = color * V{.64f, .7f, .74f};
        }
        float angle = sat(dot(sun, d));
        spread *= .2f + .7f * powf(angle, 8);
      }
      color = color + V{.024f, .014f, .006f} * spread;
    }
  } else {
    color = base * (V{.33, .41, .5} * (ao * (.7f + .29f * n.z)) +
                    V{1.25, 1.02, .76} * direct);
    color = mix(color, air(d), .65f * (1 - expf(-.003f * t)));
    if (pass >= 2) {
      if (pass >= 3 && q.k == 2) {
        float speck = fBm(x * 6.f, y * 3.5f);
        float wet = ease(
            (3.29f - y + .83f * speck - .67f * field(13 * x, y * 15)) * 1.87f);
        color = color * (.52f + .74f * speck) * (1 - .59f * wet) +
                V{.047f, .073f, .112f} * (sq(speck) * wet);
      }
      if (q.k == 7)
        color = color * (pass >= 3 ? V{.75, .59, .45} : V{.42, .38, .32});
      else
        color = color * V{.45, .52, .63} *
                (.76f + .38f * field(x * .48f, y * .74f));
    }
  }
  return color;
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
  pass = version;
  tm = camera[3].y;
  openY = camera[3].z;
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
      c = c * (1.16f / spp);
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
