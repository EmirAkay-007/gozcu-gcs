// Reads commands on stdin and answers on stdout, for tests/test_gozcu_link.py.
//   begin [refuse]                    -> REGISTERED NAME1 NAME2
//   hb T                              -> (nothing)   a heartbeat arrives at T ms
//   trk T FRAME N ID CLS AZ EL PX TAU -> (nothing)   a track report (scaled ints) at T ms
//   state T                           -> ALIVE FRESH CLOSING TAU AZ EL PX
#include <stdio.h>
#include <string.h>

#include "gozcu_link.h"

int main() {
  char cmd[16];
  while (scanf("%15s", cmd) == 1) {
    if (!strcmp(cmd, "begin")) {
      char opt[16] = "";
      if (scanf("%15[^\n]", opt) < 0) return 1;
      Bridge.refuse = strstr(opt, "refuse") != nullptr;
      const bool ok = gozcu_link::begin();
      gozcu_link::begin();  // a second call must not start the Bridge again
      printf("%d %s %s %d\n", ok, Bridge.names.at(0).c_str(), Bridge.names.at(1).c_str(),
             Bridge.begins);
    } else if (!strcmp(cmd, "hb")) {
      if (scanf("%u", &fake_millis) != 1) return 1;
      gozcu_link::on_hb(0);
    } else if (!strcmp(cmd, "trk")) {
      int f, n, id, cls, az, el, px, tau;
      if (scanf("%u %d %d %d %d %d %d %d %d", &fake_millis, &f, &n, &id, &cls, &az, &el, &px,
                &tau) != 9)
        return 1;
      gozcu_link::on_trk(f, n, id, cls, az, el, px, tau);
    } else if (!strcmp(cmd, "state")) {
      uint32_t t;
      if (scanf("%u", &t) != 1) return 1;
      const auto& k = gozcu_link::track;
      printf("%d %d %d %.2f %.2f %.2f %.1f\n", gozcu_link::mpu_alive(t), gozcu_link::fresh(t),
             gozcu_link::closing(t), static_cast<double>(gozcu_link::closing_tau(t)),
             static_cast<double>(k.az_deg), static_cast<double>(k.el_deg),
             static_cast<double>(k.px));
    }
    fflush(stdout);
  }
  return 0;
}
