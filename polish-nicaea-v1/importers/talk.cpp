#include "actor.hpp"
extern "C" void emit(Look *cast, Pose *state, float *fold, int *modes, int i, float *v, int *f, int *size) {
  Mesh m;
  V pts[68] = {};
  Actor b(cast[i], state[i], fold + 17 * 64 * i, modes[i], 2, m);
  b.make(pts, true);
  size[0] = m.v.size();
  size[1] = m.f.size();
  if (size[0] >= 500000 || size[1] >= 500000)
    return;
  for (auto a : m.v)
    for (float k : {a.p.x, a.p.y, a.p.z, a.c.x, a.c.y, a.c.z, float(a.part)})
      *v++ = k;
  for (auto a : m.f)
    for (auto k : {a.a, a.b, a.c, a.mat})
      *f++ = k;
}
