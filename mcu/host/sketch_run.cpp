// sketch/sketch.ino as it goes on the board, flying ArduPlane SITL from the MCU's port, with
// the MPU played here: gozcu_hb at 20 Hz and gozcu_trk at 10 Hz into gozcu_link's handlers,
// as the Bridge would call them. The encounter is sitl_run.cpp's: a drone closing from 5 s to
// 20 s with tau running down to 0 at 20 s; the sketch proposes at tau 10 s by itself.
//
//   mcu/host/build_sketch.sh                     # builds /tmp/gozcu_sketch
//   /tmp/gozcu_sketch right                      # right | left | ahead | above | below
//   /tmp/gozcu_sketch right inhibit              # the switch on INHIBIT: refused
//   /tmp/gozcu_sketch right mpu-off              # the MPU stops at 30 s: safe mode
//   GOZCU_PORT=5764 /tmp/gozcu_sketch right      # through tools/sketch_listen.py instead
//
// It prints the LEDs and the sketch's Monitor lines; tools/sketch_listen.py shows what the
// ground station makes of what the sketch sends.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "arduino_host.h"
#include "gozcu_link.h"

void setup();
void loop();

static int switch_level = 0;  // LOW = ARM

int host_switch(int) { return switch_level; }

static void stamp() {
  time_t now = time(nullptr);
  char buf[16];
  strftime(buf, sizeof buf, "%H:%M:%S", localtime(&now));
  printf("%s ", buf);
}

static bool line_open = false;
void host_monitor(const char* text, bool end_line) {
  if (!line_open) {
    stamp();
    printf("monitor: ");
    line_open = true;
  }
  printf("%s", text);
  if (end_line) {
    printf("\n");
    line_open = false;
  }
  fflush(stdout);
}

static const char* LED_NAME[6] = {"D5 safe mode", "D6 top left", "D7 top right", "D8 refused",
                                  "D9 bottom left", "D10 bottom right"};
static int led_state[6] = {-1, -1, -1, -1, -1, -1};

void host_led(int pin, int value) {
  const int i = pin - 5;
  if (i < 0 || i > 5 || led_state[i] == value) return;
  const bool first = led_state[i] < 0;
  led_state[i] = value;
  if (first && !value) return;  // off at start: not news
  stamp();
  printf("LED %s %s\n", LED_NAME[i], value ? "ON" : "off");
  fflush(stdout);
}

int main(int argc, char** argv) {
  const char* side = argc > 1 ? argv[1] : "right";
  const bool inhibit = argc > 2 && !strcmp(argv[2], "inhibit");
  const bool mpu_off = argc > 2 && !strcmp(argv[2], "mpu-off");
  switch_level = inhibit ? 1 : 0;
  float az = 10.0f, el = 2.0f;  // the drone at the proposal: on the right
  if (!strcmp(side, "left")) az = -10.0f;
  if (!strcmp(side, "ahead")) az = 0.5f, el = 0.0f;
  if (!strcmp(side, "above")) az = 1.0f, el = 12.0f;
  if (!strcmp(side, "below")) az = 1.0f, el = -12.0f;
  const char* port_env = getenv("GOZCU_PORT");
  const int port = port_env ? atoi(port_env) : 5763;
  if (!Serial1.connect_to("127.0.0.1", port)) {
    printf("nothing on 127.0.0.1:%d\n", port);
    return 1;
  }
  setup();
  const uint32_t t0 = millis();
  uint32_t last_hb = 0, last_trk = 0;
  int32_t counter = 0, frame = 0;
  while (millis() - t0 < 40000) {
    const uint32_t now = millis(), t = now - t0;
    const bool mpu_on = !(mpu_off && t >= 30000);
    if (mpu_on && now - last_hb >= 50) {
      last_hb = now;
      gozcu_link::on_hb(counter++);
    }
    if (mpu_on && now - last_trk >= 100) {
      last_trk = now;
      const bool closing = t >= 5000 && t < 20000;
      const int32_t tau100 = closing ? static_cast<int32_t>(20000 - t) / 10 : -100;
      gozcu_link::on_trk(frame++, closing ? 1 : 0, 7, 2, static_cast<int32_t>(az * 100),
                         static_cast<int32_t>(el * 100), 120, tau100);
    }
    loop();
    usleep(2000);
  }
  return 0;
}
