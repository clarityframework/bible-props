// Static plant bridge for the terrain renderer. Space and geometry are in metres.
#include "botany/plant.hpp"
struct Output {
  vector<Vertex> v;
  vector<Face> f;
};
extern "C" Output *grow(const char *id, int lod, int seed, float height, int winter,
                        int *counts, const Vertex **points, const Face **faces) {
  try {
    auto a = build(id, 120, height, winter ? "winter" : "summer", seed, lod);
    Output o;
    for (auto inst : a.nodes) {
      auto &m = a.part.at(inst.mesh);
      int base = int(o.v.size());
      Rot rot(inst.yaw);
      for (Vertex v : m.v) {
        v.p = (inst.base + rot(v.p) * inst.scale) * a.scale;
        v.n = rot(v.n);
        o.v.push_back(v);
      }
      for (Face f : m.f)
        o.f.push_back({f.a + base, f.b + base, f.c + base, f.mat});
    }
    auto result = new Output(move(o));
    counts[0] = int(result->v.size());
    counts[1] = int(result->f.size());
    *points = result->v.data();
    *faces = result->f.data();
    return result;
  } catch (...) {
    return nullptr;
  }
}
extern "C" void release(Output *plant) { delete plant; }
