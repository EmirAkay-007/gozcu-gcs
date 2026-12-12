// Reads commands on stdin and answers on stdout, for tests/test_latency_meter.py.
//   sw ON T          -> (nothing)   the LED switched on (1) or off (0) at T ms
//   lv LEVEL T       -> (nothing)   the MPU reported the patch's brightness at T ms
//   stat             -> READY COUNT MISSED OFF ON P50 P95 P100
//   wd ALIVE LAST T  -> GAP         the watchdog timer: ms from LAST when found missing, else 0
#include <stdio.h>
#include <string.h>

#include "latency_meter.h"

int main() {
  latency::Meter m;
  latency::WatchdogTimer wd;
  char cmd[8];
  while (scanf("%7s", cmd) == 1) {
    if (!strcmp(cmd, "sw")) {
      int on;
      unsigned t;
      if (scanf("%d %u", &on, &t) != 2) return 1;
      m.toggled(on != 0, t);
    } else if (!strcmp(cmd, "lv")) {
      int v;
      unsigned t;
      if (scanf("%d %u", &v, &t) != 2) return 1;
      m.level(v, t);
    } else if (!strcmp(cmd, "stat")) {
      printf("%d %d %d %d %d %u %u %u\n", m.ready(), m.count(), m.missed(), m.level_off(),
             m.level_on(), m.percentile(50), m.percentile(95), m.percentile(100));
    } else if (!strcmp(cmd, "wd")) {
      int alive;
      unsigned last, t;
      if (scanf("%d %u %u", &alive, &last, &t) != 3) return 1;
      printf("%u\n", wd.check(alive != 0, last, t));
    }
    fflush(stdout);
  }
  return 0;
}
