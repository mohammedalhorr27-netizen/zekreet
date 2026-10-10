// Host test: feeds the bytes the app's encoder produced (vectors.txt, written by make_vectors.cjs) through the
// controller's own parser (src/protocol.h) and prints the LEDs that end up lit. run_test.sh compares that with what
// the app meant to light.   g++ -std=c++17 -I../src test_protocol.cpp -o test_protocol && ./test_protocol < vectors.txt
#include <cstdio>
#include <cstdint>
#include <string>
#include <iostream>
#include <sstream>
#include "protocol.h"

struct Px { uint8_t r = 0, g = 0, b = 0; Px() {} Px(uint8_t a, uint8_t c, uint8_t d) : r(a), g(c), b(d) {} };
static const uint16_t N = 463;
static Px staging[N], shown[N];

int main() {
  zk::FrameParser parser;
  std::string line;
  while (std::getline(std::cin, line)) {            // one test case per line: name, then hex bytes
    std::istringstream in(line);
    std::string name; in >> name;
    for (auto &p : shown) p = Px();
    int frames = 0;
    unsigned v;
    while (in >> std::hex >> v) {
      parser.feed((uint8_t)v, [&](const uint8_t *p, uint8_t len) {
        frames++;
        if (p[0] == 'S') { if (zk::applyShow(p, len, staging, N)) for (int i = 0; i < N; i++) shown[i] = staging[i]; }
        else if (p[0] == 'C') for (int i = 0; i < N; i++) shown[i] = staging[i] = Px();
      });
    }
    parser.flush([&](const uint8_t *p, uint8_t len) {   // the quiet gap after a write: see flush()
      frames++;
      if (p[0] == 'S') { if (zk::applyShow(p, len, staging, N)) for (int i = 0; i < N; i++) shown[i] = staging[i]; }
      else if (p[0] == 'C') for (int i = 0; i < N; i++) shown[i] = staging[i] = Px();
    });
    printf("%s frames=%d dropped=%u lit=", name.c_str(), frames, parser.dropped);
    bool first = true;
    for (int i = 0; i < N; i++) if (shown[i].r || shown[i].g || shown[i].b) {
      printf("%s%d:%d.%d.%d", first ? "" : ",", i, shown[i].r, shown[i].g, shown[i].b); first = false;
    }
    printf("\n");
  }
  return 0;
}
