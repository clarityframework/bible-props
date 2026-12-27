// Read decoded RGB24 on stdin. Fixed masks apply only to the 768 x 432 noon
// view.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>
using namespace std;
constexpr int W = 768, H = 432, N = W * H;
int main() {
  float lut[256];
  for (int j = 0; j < 256; j++) {
    float z = j / 255.f;
    lut[j] = z <= .04045f ? z / 12.92f : powf((z + .055f) / 1.055f, 2.4f);
  }
  vector<unsigned char> pixels(N * 3);
  vector<float> prev(N), red(N);
  int frame = 0;
  puts("frame,y_code,sky_code,floor_code,y_linear,sky_linear,floor_linear,"
       "large_change,red_change");
  for (;;) {
    size_t n = fread(pixels.data(), 1, N * 3, stdin);
    if (!n)
      break;
    if (n != N * 3)
      return 2;
    int motion = 0, hot = 0;
    double all = 0, sky = 0, floor = 0, la = 0, ls = 0, lf = 0;
    for (int i = 0; i < N; i++) {
      int y = i / W, x = i % W;
      int r = pixels[i * 3], g = pixels[i * 3 + 1], b = pixels[i * 3 + 2];
      float C = (.2126f * r + .7152f * g + .0722f * b) / 255;
      float L = .2126f * lut[r] + .7152f * lut[g] + .0722f * lut[b];
      float R = (r >= 4 * (b + g)) ? max(0, r - g - b) / 255.f : 0;
      if (frame) {
        motion += abs(L - prev[i]) >= .10f && min(L, prev[i]) < .8f;
        hot += abs(R - red[i]) > .0625f;
      }
      prev[i] = L;
      red[i] = R;
      all += C;
      la += L;
      if (y < 106 && x >= 108 && x < 392) {
        sky += C;
        ls += L;
      }
      if (y >= 336 && x >= 164 && x < 480) {
        floor += C;
        lf += L;
      }
    }
    printf("%d,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f\n", frame, all / N,
           sky / (106 * 284), floor / (96 * 316), la / N, ls / (106 * 284),
           lf / (96 * 316), motion / double(N), hot / double(N));
    frame++;
  }
  return frame ? 0 : 1;
}
