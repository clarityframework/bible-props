// CPU audit on unrounded exported vertex positions. Metres. The spatial
// partition and coplanarity projections follow the test in jerusalem-1c-v2.
#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
#include <numeric>
#include <vector>
using namespace std;
namespace {
constexpr double eps = 1.e-5;
struct P {
  double x, y, z;
  P operator+(P b) const { return {x + b.x, y + b.y, z + b.z}; }
  P operator-(P b) const { return {x - b.x, y - b.y, z - b.z}; }
  P operator*(double k) const { return {x * k, y * k, z * k}; }
  double dot(P b) const { return x * b.x + y * b.y + z * b.z; }
  double norm() const { return dot(*this); }
  P cross(P b) const {
    return {y * b.z - z * b.y, z * b.x - x * b.z, x * b.y - y * b.x};
  }
};
struct Face {
  P q[3];
  P n;
  double len;
  P edge(int i) const { return q[(i + 1) % 3] - q[i]; }
  P near(P p) const {
    P d = p - q[0], a = edge(0), b = q[2] - q[0];
    double det = len * len, v = d.cross(b).dot(n), w = a.cross(d).dot(n);
    if (v >= 0 && w >= 0 && v + w <= det)
      return q[0] + a * (v / det) + b * (w / det);
    P best = q[0];
    double r = (best - p).norm();
    for (int i = 0; i < 3; i++) {
      P e = edge(i);
      P f = q[i] + e * clamp(e.dot(p - q[i]) / e.norm(), 0., 1.);
      double t = (f - p).norm();
      if (t < r) {
        best = f;
        r = t;
      }
    }
    return best;
  }
};
struct Box {
  float lo[3] = {1e9, 1e9, 1e9}, hi[3] = {-1e9, -1e9, -1e9};
  void add(const Box &b) {
    for (int i = 0; i < 3; i++) {
      lo[i] = min(lo[i], b.lo[i]);
      hi[i] = max(hi[i], b.hi[i]);
    }
  }
  bool hits(const Box &b) const {
    for (int i = 0; i < 3; i++)
      if (lo[i] > b.hi[i] + eps || b.lo[i] > hi[i] + eps)
        return false;
    return true;
  }
  double lower(P p) const {
    double a[] = {p.x, p.y, p.z}, r = 0;
    for (int i = 0; i < 3; i++) {
      double d = max({0., lo[i] - a[i], a[i] - hi[i]});
      r += d * d;
    }
    return r;
  }
};
struct Link {
  int left, right, root;
};
struct Item {
  Box box;
  int i;
};
struct Cell {
  Box box;
  int mid = -1, other = 0;
};
struct Hit {
  double d = 1e12;
  int a = -1, b = -1;
  P from, to;
};
struct Tree {
  vector<Face> face;
  vector<Item> items;
  vector<Cell> cells;
  vector<int> comp;
  vector<int> sizes;
  int find(int a) {
    while (comp[a] != a) {
      comp[a] = comp[comp[a]];
      a = comp[a];
    }
    return a;
  }
  void join(int a, int b) {
    a = find(a);
    b = find(b);
    if (a == b)
      return;
    if (sizes[a] < sizes[b])
      swap(a, b);
    comp[b] = a;
    sizes[a] += sizes[b];
  }
  int split(int a, int b) {
    int k = cells.size();
    Box box;
    for (int j = a; j < b; ++j)
      box.add(items[j].box);
    cells.push_back({box});
    if (b - a <= 8)
      return k;
    int dim = 0;
    for (int l = 1; l < 3; l++)
      if (box.hi[l] - box.lo[l] > box.hi[dim] - box.lo[dim])
        dim = l;
    int cut = (a + b) / 2;
    nth_element(items.begin() + a, items.begin() + cut, items.begin() + b,
                [dim](const Item &u, const Item &v) {
                  return u.box.lo[dim] + u.box.hi[dim] <
                         v.box.lo[dim] + v.box.hi[dim];
                });
    split(a, cut);
    int right = split(cut, b);
    cells[k].mid = cut;
    cells[k].other = right;
    return k;
  }
  // Positive is overlap. A separating axis with a gap is a witness
  // of disjoint triangles. Parallel faces need in-plane edge normals.
  double span(const Face &a, const Face &b, P axis) {
    double u = a.edge(0).dot(axis), v = (a.q[2] - a.q[0]).dot(axis);
    double r = (b.q[0] - a.q[0]).dot(axis), s = (b.q[1] - a.q[0]).dot(axis),
           t = (b.q[2] - a.q[0]).dot(axis);
    return min(max({0., u, v}), max({r, s, t})) -
           max(min({0., u, v}), min({r, s, t}));
  }
  bool inspect(int i, int j) {
    const Face &a = face[i], &b = face[j];
    double t = a.len * b.len;
    bool parallel = a.n.cross(b.n).norm() <= 1e-8 * t * t;
    if (!parallel && find(i) == find(j))
      return false;
    if (span(a, b, a.n) < -eps * a.len || span(a, b, b.n) < -eps * b.len)
      return false;
    bool same = parallel;
    if (parallel) {
      for (int k = 0; k < 3; k++) {
        if (abs((b.q[k] - a.q[0]).dot(a.n)) > eps * a.len ||
            abs((a.q[k] - b.q[0]).dot(b.n)) > eps * b.len)
          same = false;
        for (const Face *u : {&a, &b}) {
          P axis = u->edge(k).cross(u->n);
          double gap = span(a, b, axis), lim = eps * sqrt(axis.norm());
          if (gap < -lim)
            return false;
          if (gap <= lim)
            same = false;
        }
      }
    }
    if (!same) {
      if (find(i) == find(j))
        return false;
      for (int k = 0; k < 3; k++)
        for (int l = 0; l < 3; l++) {
          P axis = a.edge(k).cross(b.edge(l));
          double gap = span(a, b, axis);
          if (gap < 0 && gap * gap > eps * eps * axis.norm())
            return false;
        }
    }
    join(i, j);
    return same;
  }
  vector<array<int, 2>> overlaps;
  void walk(int i, int k, int a, int b) {
    const Item &f = items[i];
    const Cell &c = cells[k];
    if (i >= b - 1 || !c.box.hits(f.box))
      return;
    if (c.mid < 0) {
      for (int j = max(a, i + 1); j < b; ++j) {
        const Item &g = items[j];
        if (f.box.hits(g.box) && inspect(f.i, g.i))
          overlaps.push_back({f.i, g.i});
      }
    } else {
      walk(i, k + 1, a, c.mid);
      walk(i, c.other, c.mid, b);
    }
  }
  void closest(P p, int i, int k, int a, int b, Hit &h) {
    auto c = cells[k];
    if (c.box.lower(p) >= h.d)
      return;
    if (c.mid < 0) {
      for (int v = a; v < b; v++) {
        int j = items[v].i;
        if (comp[i] == comp[j] || items[v].box.lower(p) >= h.d)
          continue;
        P t = face[j].near(p);
        double d = (t - p).norm();
        if (d < h.d)
          h = {d, i, j, p, t};
      }
    } else {
      bool left = cells[k + 1].box.lower(p) < cells[c.other].box.lower(p);
      if (left)
        closest(p, i, k + 1, a, c.mid, h);
      closest(p, i, c.other, c.mid, b, h);
      if (!left)
        closest(p, i, k + 1, a, c.mid, h);
    }
  }
};
} // namespace
extern "C" int bonds(int n, const float *tri, int *ids, int maxpairs,
                     int *pairs, double *gap) {
  Tree t;
  t.comp.resize(n);
  iota(t.comp.begin(), t.comp.end(), 0);
  t.sizes.resize(n, 1);
  t.items.reserve(n);
  t.face.resize(n);
  for (int i = 0; i < n; i++) {
    auto &f = t.face[i];
    Box box;
    for (int j = 0; j < 3; j++) {
      auto p = tri + i * 9 + j * 3;
      f.q[j] = {p[0], p[1], p[2]};
      for (int k = 0; k < 3; k++) {
        box.lo[k] = min(box.lo[k], p[k]);
        box.hi[k] = max(box.hi[k], p[k]);
      }
    }
    f.n = f.edge(0).cross(f.q[2] - f.q[0]);
    f.len = sqrt(f.n.norm());
    if (f.len > 1.e-11)
      t.items.push_back({box, i});
  }
  int count = t.items.size();
  if (!count)
    return -1;
  t.split(0, count);
  for (int i = 0; i < count; i++)
    t.walk(i, 0, 0, count);
  int ground = max_element(t.sizes.begin(), t.sizes.end()) - t.sizes.begin();
  for (int i = 0; i < n; i++)
    ids[i] = t.face[i].len > 1.e-11 ? t.find(i) : -1;
  copy_n(ids, n, t.comp.begin());
  for (int i = 0; i < min<int>(t.overlaps.size(), maxpairs); i++)
    copy_n(t.overlaps[i].data(), 2, pairs + 2 * i);
  if (gap) {
    vector<Hit> best(n);
    for (int i = 0; i < n; i++)
      if (ids[i] >= 0 && ids[i] != ground) {
        Hit &h = best[ids[i]];
        for (auto p : t.face[i].q)
          t.closest(p, i, 0, 0, count, h);
      }
    int cnt = 0;
    for (auto &h : best)
      if (h.a >= 0) {
        double r[] = {double(h.a), double(h.b), h.from.x, h.from.y,
                      h.from.z,    h.to.x,      h.to.y,   h.to.z};
        copy_n(r, 8, gap + 8 * cnt++);
      }
    gap[8 * cnt] = -1;
  }
  return int(t.overlaps.size());
}
