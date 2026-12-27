#include "actor.hpp"
#include <fstream>
// Pose samples in local coordinates. The floor contact is set independently of travel.
int main() {
  for (int id = 0; id < 6; id++) {
    bool seat = id == 5, walk = id == 0 || id == 4, reach = id == 1 || id == 2;
    bool pale = id == 1 || id == 3 || seat;
    Look a = {};
    a.height = id == 2 ? 1.617f : seat ? 1.7f : id == 4 ? 1.66f : 1.744f;
    a.bulk = id == 2 ? .91f : 1;
    a.age = .45f;
    a.female = id == 2;
    a.hair = id == 2 ? 5 : 1;
    a.beard = id == 2 ? 0 : 2;
    a.variation = 3 * (id + 1);
    a.skin = rgb(0xad7351);
    a.whiskers = rgb(0x392722);
    a.hairColor = rgb(0x231e1b);
    a.robe = rgb(pale ? 0xe7d5b1 : 0xa37449);
    a.mantle = rgb(pale ? 0xba9170 : id == 2 ? 0x3a6572 : 0x84402e);
    a.band = rgb(pale ? 0x734633 : 0x392b24);
    a.width = 1;
    a.chin = .99f;
    a.bridge = a.gap = 1;
    a.seed = 225 + id * 8;
    a.phase = 1.4f * id;
    a.seat = .445f;
    a.clothWidth = 1;
    a.drop = .74f;
    a.sleeve = 1.3f;
    a.belt = .1f;
    a.outer = 1;
    Pose p = {};
    p.bow = seat ? .132f : reach ? .26f : .084f;
    p.yaw = id == 2 ? .176f : -.1f;
    p.foot[0] = {-.099f, seat ? .431f : walk ? .236f : .079f, 0};
    p.foot[1] = {.104f, seat ? .409f : walk ? -.203f : -.05f, 0};
    p.arm = walk ? .57f : 0;
    p.sway = walk ? .027f : 0;
    float fold[17 * 64];
    for (int j = 0; j < 17; j++)
      for (int i = 0; i < 64; i++)
        fold[j * 64 + i] = .012f * sinf(13 * tau * i / 64 + j * .163f + a.phase) +
                           .008f * sinf(7 * tau * i / 64 - j * .146f);
    Mesh m;
    Actor actor(a, p, fold, seat ? 0 : walk ? 2 : 1, 1, m);
    actor.make();
    // Fill the leg and trunk volumes missing inside the original distant robe.
    // Knees lead the ankles in the walking and sitting poses.
    m.part = 7;
    for (int side = 0; side < 2; side++) {
      float sign = 2 * side - 1;
      V f = p.foot[side];
      V hip = {.068f * sign, seat ? .066f : 0, actor.hip};
      V knee = {.09f * sign, seat ? .435f : .52f * f.y + .024f, seat ? a.seat + .031f : actor.hip * .527f};
      V lower = {f.x, f.y, .161f};
      m.tube({lower, mix(lower, knee, .32f), knee, mix(knee, hip, .51f), hip}, .031f, seat ? .036f : .053f,
             a.skin * .71f, 12, 0, 0, Flesh);
    }
    m.tube({V{0, seat ? .066f : 0, actor.hip - .024f},
            mix(V{0, seat ? .066f : 0, actor.hip}, actor.collar, .64f), actor.collar - Z * .022f},
           .085f, .056f, a.skin * .72f, 16, 0, 0, Flesh);
    ofstream file("work/actor" + to_string(id) + ".dat", ios::binary);
    for (auto tri : m.f) {
      for (int i : {tri.a, tri.b, tri.c}) {
        Vertex t = m.v[i];
        float line[] = {t.p.x, t.p.y, t.p.z, t.n.x,          t.n.y,        t.n.z,
                        t.c.x, t.c.y, t.c.z, float(tri.mat), float(t.part)};
        file.write((const char *)line, sizeof(line));
      }
    }
  }
}
