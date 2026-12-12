// Gözcü's measurement sketch: camera-to-decision latency, and how soon the watchdogs see a
// frozen MPU or a frozen camera. A sketch of its own: upload it for the measurements, then put
// the main sketch back. Needs gozcu_link.h and latency_meter.h next to it in the sketch folder.
//
// On the MPU, with this sketch running:
//   python board/perception.py --source http://<laptop-ip>:8090/cam.mjpg
//          --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --out bridge --latency-roi X,Y,W,H
//   (one line)
// (X,Y,W,H: the LED's patch of the picture; perception.py --snapshot finds it.)
//
// 1. Latency: the LED on LED_PIN switches every 0.8-1.5 s, at random so that it does not keep
//    step with the frames. After MAX_SAMPLES switches it prints p50, p95 and the worst.
// 2. Safe mode: whenever the MPU's heartbeat or its reports stop, it prints how long after the
//    last one it noticed, and lights WATCHDOG_PIN. Freeze the MPU: kill -STOP <perception's
//    pid> (both stop; kill -CONT to go on). Freeze the camera: stop the laptop's stream (only
//    the reports stop). An upper bound of the real reaction: the MCU only knows when it last
//    heard the MPU, not when it froze.
//
// Everything goes to App Lab's monitor; copy it from there.
#include <Arduino_RouterBridge.h>

#include "gozcu_link.h"
#include "latency_meter.h"

constexpr int LED_PIN = 8;       // D8: the middle LED of the five; aim the camera at it
constexpr int WATCHDOG_PIN = 5;  // D5: lit while in safe mode
constexpr uint32_t STATUS_MS = 5000;

latency::Meter meter;
latency::WatchdogTimer wd_mpu, wd_stale;
uint32_t next_switch = 0, last_status = 0, lat_reports = 0;
bool led_on = false, reported = false;

void on_lat(int32_t, int32_t level) {
  meter.level(static_cast<int>(level), millis());
  lat_reports++;
}

static void report() {
  Monitor.print("LATENCY camera->MCU over ");
  Monitor.print(meter.count());
  Monitor.print(" switches: p50 ");
  Monitor.print(meter.percentile(50));
  Monitor.print(" ms, p95 ");
  Monitor.print(meter.percentile(95));
  Monitor.print(" ms, worst ");
  Monitor.print(meter.percentile(100));
  Monitor.print(" ms; missed ");
  Monitor.println(meter.missed());
}

void setup() {
  const bool link = gozcu_link::begin();  // before Monitor.begin(): starts the Bridge once
  const bool lat = Bridge.provide_safe("gozcu_lat", on_lat);
  Monitor.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(WATCHDOG_PIN, OUTPUT);
  Monitor.println(link && lat ? "latency test: ready" : "latency test: the router refused a name");
}

void loop() {
  const uint32_t now = millis();
  if (static_cast<int32_t>(now - next_switch) >= 0) {
    led_on = !led_on;
    digitalWrite(LED_PIN, led_on ? HIGH : LOW);
    meter.toggled(led_on, now);
    next_switch = now + static_cast<uint32_t>(random(800, 1501));
  }

  const bool alive = gozcu_link::mpu_alive(now), fresh = gozcu_link::fresh(now);
  digitalWrite(WATCHDOG_PIN, alive && fresh ? LOW : HIGH);
  if (const uint32_t d = wd_mpu.check(alive, gozcu_link::hb_ms, now)) {
    Monitor.print("SAFE MODE: MPU silent, ");
    Monitor.print(d);
    Monitor.println(" ms after its last heartbeat");
  }
  if (const uint32_t d = wd_stale.check(fresh, gozcu_link::trk_ms, now)) {
    Monitor.print("SAFE MODE: perception stale, ");
    Monitor.print(d);
    Monitor.println(" ms after its last report");
  }

  if (now - last_status >= STATUS_MS) {
    last_status = now;
    Monitor.print("status: heartbeats ");
    Monitor.print(gozcu_link::hb_count);
    Monitor.print(", reports ");
    Monitor.print(gozcu_link::trk_count);
    Monitor.print(", LED levels ");
    Monitor.print(lat_reports);
    Monitor.print(" (off ");
    Monitor.print(meter.level_off());
    Monitor.print(", on ");
    Monitor.print(meter.level_on());
    Monitor.print(meter.ready() ? ")" : ") not ready: is the LED in the patch?");
    Monitor.print(", measured ");
    Monitor.print(meter.count());
    Monitor.print(", missed ");
    Monitor.println(meter.missed());
  }
  if (meter.done() && !reported) {
    reported = true;
    report();
  }
}
