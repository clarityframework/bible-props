// Rasterise an unfolded bond and generate physical relief plus tangent-space detail.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
using namespace std;
struct V2 {
  float x, y;
};
struct V {
  float x, y, z;
  V operator+(V a) const { return {x + a.x, y + a.y, z + a.z}; }
  V operator*(float b) const { return {x * b, y * b, z * b}; }
};
V mix(V a, V b, float x) { return a * (1 - x) + b * x; }
float sat(float a) { return clamp(a, 0.f, 1.f); }
float square(float a) { return a * a; }
float ease(float x) { return x * x * (3 - 2 * x); }
float step(float a, float b, float x) { return ease(sat((x - a) / (b - a))); }
uint32_t hash32(uint32_t x) {
  x ^= x >> 16;
  x *= 0x7feb352dU;
  x ^= x >> 15;
  x *= 0x846ca68bU;
  return x ^ (x >> 16);
}
float rnd(uint32_t x) { return (hash32(x) & 0xffffff) / 16777216.f; }
float noise(float u, float v, uint32_t s) {
  int x = int(floor(u)), y = int(floor(v));
  float a = ease(u - x), b = ease(v - y);
  uint32_t k = s + uint32_t(x) + y * 193763U;
  return 2 * ((rnd(k) * (1 - a) + rnd(k + 1) * a) * (1 - b) +
              (rnd(k + 193763) * (1 - a) + rnd(k + 193764) * a) * b) -
         1;
}
float fractal(float x, float z, int seed) {
  float a = 0, b = .613f;
  for (int i = 0; i < 5; i++) {
    a += b * noise(x, z, seed + i);
    float q = x;
    x = x * 1.741f + z * 1.09f;
    z = z * 1.741f - q * 1.09f;
    b *= .543f;
  }
  return a;
}
float fissure(float x, float z, uint32_t s) {
  float a = 9, b = 9;
  int u = floor(x), v = floor(z);
  for (int i = u - 1; i <= u + 1; i++)
    for (int j = v - 1; j <= v + 1; j++) {
      uint32_t k = uint32_t(i) + j * 137703U + s;
      float q = square(x - i - rnd(k)) + square(z - j - rnd(k + 3117));
      if (q < a) {
        b = a;
        a = q;
      } else if (q < b)
        b = q;
    }
  return sqrtf(b) - sqrtf(a);
}
struct Config {
  float width, height, depth, age;
  V base, mortar;
  int kind, finish, seed;
  float left, right, bottom, spring;
  int arch;
};
struct Piece {
  int first, count, pin, role;
  float scale, variation, rise, red, blue, slant;
};
struct Sample {
  int index = 0;
  float dist = 0;
};
struct RGB {
  unsigned char r, g, b;
};
unsigned char pixel8(float a) { return static_cast<unsigned char>(clamp(a + .5f, 0.f, 255.f)); }
extern "C" int bake(Config *c, Piece *pieces, int n, V2 *xy, int W, int H, RGB *color, RGB *normal,
                    float *heights, int *labels, uint8_t *cover) {
  int kind = c->kind;
  float w = c->width, h = c->height, t = c->depth, age = c->age, dx = (w + 2 * t) / W, dz = h / H;
  uint32_t seed = hash32(c->seed + 589);
  vector<Sample> raster(size_t(W) * H);
  int overlap = 0;
  for (int i = 1; i <= n; i++) {
    auto f = pieces[i];
    V2 *p = xy + f.first;
    float xmin = 100, xmax = -100, zmin = 100, zmax = -100;
    for (int j = 0; j < f.count; j++) {
      xmin = min(xmin, p[j].x);
      xmax = max(xmax, p[j].x);
      zmin = min(zmin, p[j].y);
      zmax = max(zmax, p[j].y);
    }
    int A = max(0, int((xmin + t) / dx)), B = min(W, int((xmax + t) / dx) + 1),
        C = max(0, int((h - zmax) / dz)), D = min(H, int((h - zmin) / dz) + 1);
#pragma omp parallel for reduction(+ : overlap) if ((B - A) * (D - C) > 110000)
    for (int v = C; v < D; v++)
      for (int u = A; u < B; u++) {
        float x = (u + .5f) * dx - t, z = h - (v + .5f) * dz, dist = 100;
        bool inside = false;
        for (int j = 0; j < f.count; j++) {
          auto a = p[j], b = p[j + 1];
          float ex = b.x - a.x, ez = b.y - a.y, X = x - a.x, Z = z - a.y;
          if ((a.y > z) != (b.y > z) && X < ex * Z / ez)
            inside = !inside;
          float k = sat((X * ex + Z * ez) / max(1.e-17f, ex * ex + ez * ez));
          dist = min(dist, square(X - ex * k) + square(Z - ez * k));
        }
        if (inside) {
          auto &s = raster[u + W * v];
          if (s.index)
            overlap++;
          s = {i, sqrtf(dist)};
        }
      }
  }
  vector<float> micro(size_t(W) * H);
  bool loose = kind == 0 || kind == 1 || kind == 5;
  float warp[] = {.035f, .031f, .0017f, .0094f, .0037f, .023f};
  float amp[] = {.022f, .020f, .014f, .014f, .0095f, .022f};
  float weather[] = {1.14f, .92f, .51f, .9f, .44f, 1.f};
  float stream = .39f * w + .29f * w * rnd(seed + 12);
#pragma omp parallel for schedule(dynamic, 4)
  for (int v = 0; v < H; v++)
    for (int u = 0; u < W; u++) {
      int k = v * W + u;
      float x = (u + .5f) * dx - t, z = h - (v + .5f) * dz;
      float big = fractal(x * 2.15f, z * 2.7f, seed), med = fractal(x * 14, z * 15, seed + 81),
            grit = fractal(63 * x, 61 * z, seed + 98);
      float fine = noise(x * 248, z * 236, seed + 77), dust = noise(604 * x, 530 * z, seed + 117);
      float ripple = fractal(x * 6, z * 7, seed + 8);
      float corner = min(abs(x), abs(w - x));
      float lip = 10;
      if (c->right > c->left) {
        float q = abs(x - w * .5f) - (c->right - c->left) * .5f;
        lip = z > c->spring   ? (c->arch ? abs(hypot(x - w * .5f, z - c->spring) - (c->right - c->left) * .5f)
                                         : hypot(max(q, 0.f), z - c->spring))
              : z < c->bottom ? hypot(max(q, 0.f), c->bottom - z)
                              : abs(q);
      }
      float gain = warp[kind] * (.7f + .44f * age) *
                   (.06f + .94f * step(0, .083f, min(min(lip, min(corner, z)), h - z)));
      float ax = x + gain * (.7f * big + .76f * fractal(x * 7, z * 6, seed + 410) + .18f * med);
      float az = z + gain * (.77f * ripple + .45f * fractal(x * 2, z * 4, seed + 31) + .15f * grit);
      float fx = clamp((ax + t) / dx - .5f, 0.f, W - 1.0001f),
            fy = clamp((h - az) / dz - .5f, 0.f, H - 1.0001f);
      int i = min(W - 2, int(fx)), j = min(H - 2, int(fy));
      float qx = fx - i, qz = fy - j;
      float a = raster[i + j * W].dist * (1 - qx) + raster[i + 1 + j * W].dist * qx;
      float b = raster[i + (j + 1) * W].dist * (1 - qx) + raster[i + 1 + (j + 1) * W].dist * qx;
      float d = a * (1 - qz) + b * qz;
      int id = raster[int(fx + .5f) + int(fy + .5f) * W].index;
      auto r = pieces[id];
      uint32_t key = hash32(seed + id * 199U);
      float stone = fractal(x * 7 + r.slant * 6 * z, 16 * z + 1.4f * r.slant * x, key);
      float stripe = fractal(x * 13 + 3 * med, 90 * z + 12 * x * r.slant + 1.7f * med, key + 192);
      float wear = weather[kind] * (.4f + .6f * age);
      float fragment = step(.22f, .69f, .42f * med + .51f * stone + .44f * grit + .22f * fine);
      d -= wear * min(r.scale, .024f) * (.09f + .52f * fragment + .12f * max(grit, 0.f));
      float mask = id ? step(-.0009f, .0014f, d) : 0;
      if (!id)
        d = 0;
      float edge = step(.0f, min(r.scale, .055f) * (.8f + .3f * r.slant), d);
      float shoulder = step(0, .005f, d);
      float joint = fractal(x * 19, z * 24, seed + 671);
      float pore = max(.0f, grit * .64f + fine * .45f + dust * .123f + med * .115f - .29f);
      float voids = step(.018f, .211f, pore);
      float aggregate = step(.38f, .57f, grit * .47f + fine * .53f + .25f * dust);
      float mottled = fractal(x * 2.3f, z * 2.4f, key + 219);
      float strat = (kind == 1 || kind == 5 || kind == 2) ? stripe : 0;
      float pebble = step(.46f, .67f, fine * .6f + grit * .4f + dust * .29f);
      float pale = step(.142f, .45f, med * .54f + mottled * .37f + grit * .31f + fine * .25f);
      float chisel = 0;
      if (kind == 2 && id) {
        float boss = step(.024f, .034f, d + grit * .003f + stone * .006f);
        edge = step(0, .006f, d) * .26f + boss * .74f;
        chisel = (1 - boss) *
                 sin(x * 978 + 260 * z + r.slant * (42 * x - 15 * z) + grit * .61f + 5 * mottled + 2 * med);
        strat += chisel * .4f;
        stone *= .34f + .83f * boss;
      }
      float weathering = .81f + .19f * step(.014f, .63f, z + .19f * big) + .087f * big + .04f * ripple;
      float wet = step(.24f, .76f,
                       1 - abs(x - stream + .03f * ripple) * 3.26f + .29f * big + .1f * med +
                           .17f * noise(63 * x, 3 * z, seed + 32));
      weathering -= wet * age * .15f;
      V principal = c->base;
      if (kind == 5 && r.role)
        principal = {187, 163, 127};
      if ((kind == 3 || kind == 4) && r.role == 2)
        principal = {186, 154, 104};
      if (kind == 0)
        principal = principal + V{22, 21, 20} * (pale * .76f);
      float texture = .089f * stone + .054f * mottled + .048f * grit + .041f * fine + .044f * dust +
                      .056f * strat + .047f * pale;
      float holes = kind == 0 ? .56f : (kind == 1 ? .26f : .177f);
      float value = (1 + texture - holes * voids + aggregate * .16f + .1f * pebble) *
                    (.75f + .25f * shoulder) * (.91f + .09f * edge);
      V stonecol =
          (principal + V{r.red, .19f * r.red, r.blue} * (kind == 0 ? .28f : .64f)) * (r.variation * value);
      V earth = c->mortar * (.89f + .123f * joint + .084f * med + .15f * grit + .091f * fine + .079f * dust +
                             .34f * pebble - .19f * voids);
      V col = mix(earth, stonecol, mask);
      float level = amp[kind] * (r.rise * (.35f * shoulder + .65f * edge) + .237f * stone + .15f * mottled);
      if (r.pin)
        level = .006f + level * .59f;
      float Hs = -.004f + .004f * joint + .0024f * med;
      Hs = Hs * (1 - mask) + level * mask;
      float slope = .00061f * grit + .00019f * fine + .000091f * dust + .00026f * strat + .00022f * pebble -
                    .00054f * voids - .00046f * fragment;
      if (kind == 0)
        slope -= .00081f * voids;
      float layer = 0;
      if (c->finish) {
        bool lime = c->finish == 1;
        float border = min(corner, lip);
        float erode = .54f * step(.44f, 0, border) + .87f * step(.85f, .0f, z) + .58f * wet;
        erode += (.47f * big + .32f * ripple + .265f * med + .10f * grit + .054f * fine);
        float strength = erode + 1.12f * age - 1.28f;
        layer = step(.019f, -.011f, strength);
        float crack = fissure((x + .014f * ripple + .003f * grit) * 2.4f,
                              (z + .03f * big + .005f * med) * 2.8f, seed + 11);
        float fiss = age * step(.012f, .001f, crack) * step(-.11f, .27f, big + .59f * med + .39f * ripple);
        float lift = step(-.14f, .0f, strength);
        // Arced sweeps and four short finger trails, interrupted by the next pass.
        float wave = fractal(x * 3, 4 * z, seed + 269);
        float sweep = (z + .12f * sinf(6.1f * x + 1.2f * big + 2.3f * z) + .036f * wave) * 6.f;
        float stroke = fractal(3 * x, sweep * 4, seed + 411);
        float comb = step(.22f, .58f, sweep - floor(sweep)) * step(.83f, .66f, sweep - floor(sweep)) *
                     step(-.21f, .38f, mottled) * sinf(54 * sweep);
        float run = noise(36 * x + .3f * ripple, z * 1.7f, seed + 340);
        V coat = lime ? V{222, 207, 177} : V{177, 119, 73};
        V paint = coat * (.986f + .048f * big + .044f * wave + .026f * stroke + .025f * comb + .031f * grit +
                          .026f * fine + .021f * dust - .43f * fiss - .17f * lift + .042f * run * wet);
        col = mix(col, paint, layer);
        float top = .0246f + .0017f * big + .0012f * wave + .001f * stroke + .00051f * comb - .001f * fiss -
                    .0024f * lift;
        Hs = Hs * (1 - layer) + max(Hs + .00089f, top) * layer;
        slope = slope * (1 - layer) +
                layer * ((lime ? .00023f : .0004f) * grit + .000128f * fine + .000072f * dust -
                         .00146f * fiss + .00045f * stroke + .00035f * comb);
      }
      cover[k] = pixel8(layer * 255);
      labels[k] = mask > .5f ? id : 0;
      col = col * weathering;
      color[k] = {pixel8(col.x), pixel8(col.y), pixel8(col.z)};
      heights[k] = clamp(Hs, -.010f, .0295f);
      micro[k] = slope + .36f * Hs;
    }
#pragma omp parallel for
  for (int j = 0; j < H; j++)
    for (int i = 0; i < W; i++) {
      int q = j * W + i;
      float X = (micro[q - (i > 0)] - micro[q + (i < W - 1)]) / (2 * dx);
      float Y = (micro[q - (j > 0 ? W : 0)] - micro[q + (j < H - 1 ? W : 0)]) / (2 * dz);
      float f = 127.5f / sqrtf(X * X + Y * Y + 1);
      normal[q] = {pixel8(127.5f + X * f), pixel8(127.5f + Y * f), pixel8(127.5f + f)};
    }
  return overlap;
}
