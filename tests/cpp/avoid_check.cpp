// Reads commands on stdin and answers on stdout, for tests/test_avoid_cpp.py to hold
// mcu/avoid.cpp against tools/avoid.py.
//   choose AZ EL                                   -> M
//   refuse M SW LAT_E7 LON_E7 ALT HDG ASPD ROLL PITCH MODE  -> WHY
//   dest M LAT_E7 LON_E7 ALT HDG                   -> LAT_E7 LON_E7 ALT
//   begin M LAT_E7 LON_E7 ALT HDG MODE T           -> (nothing)
//   loop THREAT TAU MODE T                         -> SEND ACTIVE END TRIES GAVE_UP
//   ack COMMAND RESULT                             -> (nothing)
#include <stdio.h>
#include <string.h>

#include "avoid.h"

using namespace gozcu;

int main() {
  char cmd[16];
  Avoider avoider;
  Vehicle v;
  while (scanf("%15s", cmd) == 1) {
    if (!strcmp(cmd, "choose")) {
      float az, el;
      if (scanf("%f %f", &az, &el) != 2) return 1;
      printf("%d\n", choose(az, el));
    } else if (!strcmp(cmd, "refuse")) {
      int m, sw;
      Vehicle x;
      if (scanf("%d %d %d %d %f %f %f %f %f %u", &m, &sw, &x.lat_e7, &x.lon_e7, &x.rel_alt_m,
            &x.heading_deg, &x.airspeed, &x.roll_deg, &x.pitch_deg, &x.mode) != 10) return 1;
      printf("%d\n", refuse(static_cast<Manoeuvre>(m), x, sw != 0));
    } else if (!strcmp(cmd, "dest")) {
      int m;
      Vehicle x;
      if (scanf("%d %d %d %f %f", &m, &x.lat_e7, &x.lon_e7, &x.rel_alt_m, &x.heading_deg) != 5) return 1;
      const Target t = destination(static_cast<Manoeuvre>(m), x);
      printf("%d %d %.3f\n", t.lat_e7, t.lon_e7, static_cast<double>(t.rel_alt_m));
    } else if (!strcmp(cmd, "begin")) {
      int m;
      unsigned t;
      if (scanf("%d %d %d %f %f %u %u", &m, &v.lat_e7, &v.lon_e7, &v.rel_alt_m, &v.heading_deg,
            &v.mode, &t) != 7) return 1;
      avoider.begin(static_cast<Manoeuvre>(m), v, t);
    } else if (!strcmp(cmd, "loop")) {
      int threat;
      float tau;
      unsigned t;
      if (scanf("%d %f %u %u", &threat, &tau, &v.mode, &t) != 4) return 1;
      const Send s = avoider.loop(threat != 0, tau, v, t);
      printf("%d %d %d %d %d\n", static_cast<int>(s), avoider.active(),
             static_cast<int>(avoider.last_end()), avoider.tries(), avoider.gave_up());
    } else if (!strcmp(cmd, "ack")) {
      unsigned c, r;
      if (scanf("%u %u", &c, &r) != 2) return 1;
      avoider.ack(static_cast<uint16_t>(c), static_cast<uint8_t>(r));
    }
    fflush(stdout);
  }
  return 0;
}
