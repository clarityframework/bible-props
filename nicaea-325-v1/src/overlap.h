// Full triangle-pair audit on the exported world geometry. Subdivide in
// world space, then test coplanarity and strict interior overlap by SAT.
#include <array>
namespace contact {
struct D {
  double x, y, z;
  D operator-(D b) const { return {x - b.x, y - b.y, z - b.z}; }
  double dot3(D b) const { return x * b.x + y * b.y + z * b.z; }
  D outer(D b) const {
    return {y * b.z - z * b.y, z * b.x - x * b.z, x * b.y - y * b.x};
  }
};
struct Box {
  float lo[3] = {1e9f, 1e9f, 1e9f}, hi[3] = {-1e9f, -1e9f, -1e9f};
  void add(const Box &b) {
    for (int i = 0; i < 3; ++i) {
      lo[i] = min(lo[i], b.lo[i]);
      hi[i] = max(hi[i], b.hi[i]);
    }
  }
  bool hits(const Box &b) const {
    for (int i = 0; i < 3; ++i)
      if (lo[i] > b.hi[i] + .00001f || b.lo[i] > hi[i] + .00001f)
        return false;
    return true;
  }
};
struct Face {
  Box box;
  int mesh, index;
  void points(D *p) const {
    const Shape &obj = objects[mesh];
    const Tri &tri = obj.f[index];
    int a[] = {tri.i, tri.j, tri.k};
    for (int k = 0; k < 3; k++) {
      V v = obj.v[a[k]].p;
      p[k] = {v.x, v.y, v.z};
    }
  }
};
struct Cell {
  Box box;
  int mid = -1, other;
};
struct Test {
  vector<Cell> cells;
  vector<Face> faces;
  int split(int a, int b) {
    int k = cells.size();
    Box box;
    for (int j = a; j < b; ++j)
      box.add(faces[j].box);
    cells.push_back({box, -1, 0});
    if (b - a <= 8)
      return k;
    int dim = 0;
    for (int l = 1; l < 3; l++)
      if (box.hi[l] - box.lo[l] > box.hi[dim] - box.lo[dim])
        dim = l;
    int cut = (a + b) / 2;
    nth_element(faces.begin() + a, faces.begin() + cut, faces.begin() + b,
                [dim](const Face &u, const Face &v) {
                  return u.box.lo[dim] + u.box.hi[dim] <
                         v.box.lo[dim] + v.box.hi[dim];
                });
    split(a, cut);
    int right = split(cut, b);
    cells[k].mid = cut;
    cells[k].other = right;
    return k;
  }
  bool match(const Face &a, const Face &b) const {
    if (!a.box.hits(b.box))
      return false;
    D p[3], q[3];
    a.points(p);
    b.points(q);
    D n = (p[1] - p[0]).outer(p[2] - p[0]);
    D m = (q[1] - q[0]).outer(q[2] - q[0]);
    double nn = n.dot3(n), mm = m.dot3(m);
    if (nn < 1e-20 || mm < 1e-20)
      return false;
    D v = n.outer(m);
    if (v.dot3(v) > 1e-8 * nn * mm)
      return false;
    for (int i = 0; i < 3; i++) {
      double d = (q[i] - p[0]).dot3(n), e = (p[i] - q[0]).dot3(m);
      if (d * d > 1e-10 * nn || e * e > 1e-10 * mm)
        return false;
    }
    for (auto r : {p, q})
      for (int k = 0; k < 3; k++) {
        D edge = (r[(k + 1) % 3] - r[k]).outer(n);
        double lo[2] = {1e30, 1e30}, hi[2] = {-1e30, -1e30};
        for (int i = 0; i < 3; ++i) {
          double u = (p[i] - r[k]).dot3(edge), w = (q[i] - r[k]).dot3(edge);
          lo[0] = min(lo[0], u);
          hi[0] = max(hi[0], u);
          lo[1] = min(lo[1], w);
          hi[1] = max(hi[1], w);
        }
        double gap = min(hi[0], hi[1]) - max(lo[0], lo[1]);
        if (gap <= 0 || gap * gap <= edge.dot3(edge) * 1e-10)
          return false;
      }
    return true;
  }
  using Pair = array<int, 4>;
  void walk(int i, int k, int a, int b, vector<Pair> &found) const {
    const Face &f = faces[i];
    const Cell &c = cells[k];
    if (i >= b - 1 || !c.box.hits(f.box))
      return;
    if (c.mid < 0) {
      for (int j = max(a, i + 1); j < b; ++j) {
        const Face &g = faces[j];
        if (match(f, g))
          found.push_back({f.mesh, f.index, g.mesh, g.index});
      }
    } else {
      walk(i, k + 1, a, c.mid, found);
      walk(i, c.other, c.mid, b, found);
    }
  }
};
} // namespace contact
extern "C" int overlap(const int *counts, int capacity, int *pairs) {
  using namespace contact;
  Test t;
  int n = 0;
  for (int m = 0; m < int(objects.size()); m++)
    n += counts[m];
  t.faces.reserve(n);
  for (int m = 0; m < int(objects.size()); m++)
    for (int j = 0; j < counts[m]; j++) {
      Face f = {{}, m, j};
      D p[3];
      f.points(p);
      for (auto r : p) {
        float v[] = {float(r.x), float(r.y), float(r.z)};
        for (int a = 0; a < 3; a++) {
          f.box.lo[a] = min(f.box.lo[a], v[a]);
          f.box.hi[a] = max(f.box.hi[a], v[a]);
        }
      }
      t.faces.push_back(f);
    }
  t.cells.reserve(n / 2);
  t.split(0, n);
  int total = 0;
#pragma omp parallel
  {
    vector<Test::Pair> found;
#pragma omp for schedule(dynamic, 4096)
    for (int i = 0; i < n; i++)
      t.walk(i, 0, 0, n, found);
#pragma omp critical
    for (auto match : found) {
      if (total < capacity)
        copy(match.begin(), match.end(), pairs + 4 * total);
      total++;
    }
  }
  return total;
}
