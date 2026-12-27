#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <embree4/rtcore.h>
#include <omp.h>
#include <utility>
#include <vector>
using namespace std;
constexpr float pi = 3.14159265f, rad = pi / 180;
struct V {
  float x = 0, y = 0, z = 0;
  V operator+(V b) const { return {x + b.x, y + b.y, z + b.z}; }
  V operator-(V b) const { return {x - b.x, y - b.y, z - b.z}; }
  V operator-() const { return {-x, -y, -z}; }
  V operator*(V b) const { return {x * b.x, y * b.y, z * b.z}; }
  V operator*(float k) const { return {k * x, k * y, k * z}; }
  V operator/(float k) const { return *this * (1 / k); }
};
constexpr V Z{0, 0, 1}, X{1, 0, 0}, Y{0, 1, 0}, W{1, 1, 1};
inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline float sq(float a) { return a * a; }
inline float len(V a) { return sqrtf(dot(a, a)); }
inline V unit(V a) { return a / max(1e-12f, len(a)); }
inline V cross(V a, V b) {
  return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}
template <class T> inline T mix(T a, T b, float k) { return a + (b - a) * k; }
inline float sat(float a) { return min(1.f, max(0.f, a)); }
inline float curve(float k) { return k * k * (3 - 2 * k); }
inline float ramp(float a, float b, float x) { return curve(sat((x - a) / (b - a))); }
inline float bell(float x) { return expf(-x * x); }
inline V col(int c) {
  return V{float(c >> 16 & 255), float(c >> 8 & 255), float(c & 255)} / 255.f;
}
inline uint32_t scramble(uint32_t i) {
  i ^= i >> 16;
  i *= 0x7feb352d;
  i ^= i >> 15;
  i *= 0x846ca68b;
  return i ^ (i >> 16);
}
inline float pick(uint32_t i) { return float(scramble(i) >> 8) / 16777216.f; }
struct Rand {
  uint32_t key;
  float operator()(float a = 0, float b = 1) { return mix(a, b, pick(++key)); }
};
inline float noise(float x, float y, uint32_t seed = 0) {
  constexpr uint32_t dx = 0xC897B335, dy = 0x5d583655;
  int i = floorf(x), j = floorf(y);
  float s = curve(x - i), t = curve(y - j);
  uint32_t n = i * dx + j * dy + seed;
  return mix(mix(pick(n), pick(n + dx), s), mix(pick(n + dy), pick(n + dx + dy), s), t);
}
inline float fb(float x, float y, int n = 5) {
  float v = 0, w = .52f;
  for (int k = 0; k < n; k++) {
    v += w * noise(x, y, k * 3467);
    float a = x * 1.82f + y * .972f;
    y = -x * .972f + y * 1.82f + 3.8f;
    x = a - 1.3f;
    w *= .5f;
  }
  return v;
}
inline float ridge(float x, float y, int n = 6) {
  float a = 0, w = .58f;
  for (int i = 0; i < n; i++) {
    float r = 1 - fabsf(noise(x, y, 23 * i) * 2 - 1);
    a += w * r * r;
    float b = x * 1.75f - y * 1.05f;
    y = 1.05f * x + 1.75f * y + 4.7f;
    x = b - .6f;
    w *= .48f;
  }
  return a;
}
struct Lens {
  V eye, aim, right, up;
  float lens;
  Lens(const float *p)
      : eye{p[0], p[1], p[2]}, aim(unit(V{p[3], p[4], p[5]} - eye)), right(unit(cross(aim, Z))),
        up(cross(right, aim)), lens(p[6]) {}
  V ray(float x, float y) { return unit(aim * lens + right * x + up * y); }
};
