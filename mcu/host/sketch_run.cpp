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
//   /tmp/gozcu_sketch bridge 120                 # no MPU played here: the reports come from
//                                                # perception.py --out bridge, for 120 s
//
// With "bridge" it stands in for arduino-router too: it listens on the router's own socket,
// /var/run/arduino-router.sock (or GOZCU_BRIDGE_SOCK), and hands gozcu_hb and gozcu_trk to the
// sketch. So the camera's picture, perception, the sketch and the autopilot run as one chain.
//
// It prints the LEDs and the sketch's Monitor lines; tools/sketch_listen.py shows what the
// ground station makes of what the sketch sends.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <time.h>
#include <unistd.h>

#include <vector>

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

// arduino-router's end of the Bridge: MessagePack-RPC notifications, [2, method, [ints...]].
class BridgeSocket {
 public:
  bool listen_on(const char* path) {
    sockaddr_un a{};
    a.sun_family = AF_UNIX;
    if (strlen(path) >= sizeof a.sun_path) return false;
    memcpy(a.sun_path, path, strlen(path));
    unlink(path);
    server_ = socket(AF_UNIX, SOCK_STREAM | SOCK_NONBLOCK, 0);
    return server_ >= 0 && !bind(server_, reinterpret_cast<sockaddr*>(&a), sizeof a) &&
           !listen(server_, 1);
  }

  void poll() {
    if (client_ < 0) {
      client_ = accept4(server_, nullptr, nullptr, SOCK_NONBLOCK);
      if (client_ < 0) return;
      buf_.clear();
      stamp();
      printf("bridge: perception connected\n");
    }
    uint8_t in[4096];
    ssize_t n;
    while ((n = read(client_, in, sizeof in)) > 0) buf_.insert(buf_.end(), in, in + n);
    if (n == 0) {
      close(client_);
      client_ = -1;
      stamp();
      printf("bridge: perception gone\n");
    }
    size_t used = 0;
    while (one(&used)) {
    }
    buf_.erase(buf_.begin(), buf_.begin() + static_cast<long>(used));
    fflush(stdout);
  }

 private:
  // One whole message from *at; false when the rest of it has not come yet.
  bool one(size_t* at) {
    size_t p = *at;
    long kind = 0, len = 0, args[8] = {};
    if (!head(&p, 0x90, &len) || !number(&p, &kind)) return false;
    if (p >= buf_.size() || (buf_[p] & 0xe0) != 0xa0) return false;
    const size_t name_len = buf_[p++] & 0x1f;
    if (p + name_len > buf_.size()) return false;
    const char* name = reinterpret_cast<const char*>(&buf_[p]);
    p += name_len;
    if (!head(&p, 0x90, &len)) return false;
    for (long i = 0; i < len; i++) {
      long v = 0;
      if (!number(&p, &v)) return false;
      if (i < 8) args[i] = v;
    }
    if (kind == 2 && name_len == 8 && !memcmp(name, "gozcu_hb", 8)) {
      gozcu_link::on_hb(static_cast<int32_t>(args[0]));
    } else if (kind == 2 && name_len == 9 && !memcmp(name, "gozcu_trk", 9) && len == 8) {
      int32_t a[8];
      for (int i = 0; i < 8; i++) a[i] = static_cast<int32_t>(args[i]);
      gozcu_link::on_trk(a[0], a[1], a[2], a[3], a[4], a[5], a[6], a[7]);
    }
    *at = p;
    return true;
  }

  bool head(size_t* p, uint8_t kind, long* n) {
    if (*p >= buf_.size() || (buf_[*p] & 0xf0) != kind) return false;
    *n = buf_[(*p)++] & 0x0f;
    return true;
  }

  bool number(size_t* p, long* v) {
    if (*p >= buf_.size()) return false;
    const uint8_t t = buf_[(*p)++];
    if (t < 0x80 || t >= 0xe0) {
      *v = static_cast<int8_t>(t);
      return true;
    }
    if (t < 0xcc || t > 0xd3) return false;
    const int bytes = 1 << ((t - 0xcc) & 3);  // cc-cf: unsigned, d0-d3: signed, 1-8 bytes
    if (*p + static_cast<size_t>(bytes) > buf_.size()) return false;
    uint64_t u = 0;
    for (int i = 0; i < bytes; i++) u = u << 8 | buf_[(*p)++];
    if (t >= 0xd0 && bytes < 8 && u >> (bytes * 8 - 1)) u |= ~0ull << (bytes * 8);
    *v = static_cast<long>(u);
    return true;
  }

  int server_ = -1, client_ = -1;
  std::vector<uint8_t> buf_;
};

int main(int argc, char** argv) {
  const char* side = argc > 1 ? argv[1] : "right";
  const bool bridge = !strcmp(side, "bridge");
  const uint32_t run_ms = bridge && argc > 2 ? strtoul(argv[2], nullptr, 10) * 1000 : 40000;
  const bool inhibit = argc > 2 && !strcmp(argv[2], "inhibit");
  const bool mpu_off = argc > 2 && !strcmp(argv[2], "mpu-off");
  switch_level = inhibit ? 1 : 0;
  float az = 10.0f, el = 2.0f;  // the drone at the proposal: on the right
  if (!strcmp(side, "left")) az = -10.0f;
  if (!strcmp(side, "ahead")) az = 0.5f, el = 0.0f;
  if (!strcmp(side, "above")) az = 1.0f, el = 12.0f;
  if (!strcmp(side, "below")) az = 1.0f, el = -12.0f;
  BridgeSocket router;
  if (bridge) {
    const char* path = getenv("GOZCU_BRIDGE_SOCK");
    if (!path) path = "/var/run/arduino-router.sock";
    if (!router.listen_on(path)) {
      printf("cannot listen on %s\n", path);
      return 1;
    }
  }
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
  while (millis() - t0 < run_ms) {
    if (bridge) {
      router.poll();
      loop();
      usleep(2000);
      continue;
    }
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
