// example.ino and avoid.cpp, as they are, flying ArduPlane SITL from the MCU's port: the
// MCU's avoidance tried on the computer before it goes on the board. It plays an encounter:
// a drone closing from 5 s to 20 s, the proposal at 10 s, approved at once (AUTO mode).
//
//   mcu/host/build.sh          # builds /tmp/gozcu_mcu
//   /tmp/gozcu_mcu left        # right | left | ahead | above | below; SITL on 127.0.0.1:5763
#include <stdio.h>
#include <string.h>
#include <time.h>

#include "avoid.h"
#include "arduino_host.h"

using gozcu::Manoeuvre;

void setup();
void loop();
uint8_t propose(float az_deg, float el_deg, bool switch_armed, Manoeuvre* manoeuvre);
void approved(Manoeuvre manoeuvre);
extern bool closing_track;
extern float closing_tau;
extern gozcu::Avoider avoider;

// example.ino's LEDs, D6 to D10: four corners and the refusal in the middle.
static const char* LED_NAME[5] = {"D6 top left", "D7 top right", "D8 refused", "D9 bottom left",
                                  "D10 bottom right"};
static int led_state[5] = {0, 0, 0, 0, 0};

static void stamp() {
  time_t now = time(nullptr);
  char buf[16];
  strftime(buf, sizeof buf, "%H:%M:%S", localtime(&now));
  printf("%s ", buf);
}

void host_led(int pin, int value) {
  const int i = pin - 6;  // example.ino's pins 6..10
  if (i < 0 || i > 4 || led_state[i] == value) return;
  led_state[i] = value;
  stamp();
  printf("LED %s %s\n", LED_NAME[i], value ? "ON" : "off");
  fflush(stdout);
}

int main(int argc, char** argv) {
  const char* side = argc > 1 ? argv[1] : "right";
  float az = 10.0f, el = 2.0f;  // the encounter's drone at the proposal: on the right
  if (!strcmp(side, "left")) az = -10.0f;
  if (!strcmp(side, "ahead")) az = 0.5f, el = 0.0f;
  if (!strcmp(side, "above")) az = 1.0f, el = 12.0f;
  if (!strcmp(side, "below")) az = 1.0f, el = -12.0f;
  if (!Serial1.connect_to("127.0.0.1", 5763)) {
    printf("no SITL on 127.0.0.1:5763\n");
    return 1;
  }
  setup();
  const uint32_t t0 = millis();
  bool proposed = false;
  int last_result = 255;
  bool was_active = false;
  while (millis() - t0 < 35000) {
    const uint32_t t = millis() - t0;
    closing_track = t >= 5000 && t < 20000;  // as fake_gozcu.py's encounter: τ 0 at 20 s
    closing_tau = closing_track ? (20000 - t) / 1000.0f : -1.0f;
    if (!proposed && t >= 10000) {
      proposed = true;
      Manoeuvre m;
      const uint8_t why = propose(az, el, true, &m);
      stamp();
      printf("proposal: manoeuvre %d, G_WHY %d\n", m, why);
      if (why == 0) approved(m);
    }
    loop();
    if (avoider.active() != was_active) {
      was_active = avoider.active();
      stamp();
      if (was_active) {
        const gozcu::Target& tg = avoider.target();
        printf("avoiding: to %.6f, %.6f, %.0f m; back to mode %u after\n", tg.lat_e7 / 1e7,
               tg.lon_e7 / 1e7, static_cast<double>(tg.rel_alt_m), avoider.previous_mode());
      } else {
        static const char* END[4] = {"going", "clear: back to the previous mode", "timeout: back to the previous mode", "pilot took over: nothing sent"};
        printf("avoidance over, %s\n", END[static_cast<int>(avoider.last_end())]);
      }
    }
    if (avoider.last_result() != last_result) {  // the first answer, or a different one
      last_result = avoider.last_result();
      stamp();
      printf("autopilot answered: MAV_RESULT %d\n", last_result);
    }
    fflush(stdout);
    usleep(2000);
  }
  return 0;
}
