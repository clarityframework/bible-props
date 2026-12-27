#include "action.hpp"
int main() {
  for (int id : {0, 1}) {
    Field q({id ? River : Lake, 0, 31, 0, 0, 62, .532f, .5f, .962f, 1, 0});
    for (auto w : q.waves)
      printf("%.9g %.9g %.9g %.9g %.9g\n", w.x, w.y, w.amp, w.omega, w.phase);
  }
}
