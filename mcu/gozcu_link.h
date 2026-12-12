// Gözcü's MPU -> MCU link over the UNO Q's Bridge: the sketch's end of gozcu-model's
// board/bridge_out.py (perception.py --out bridge). Header only: include it in the sketch,
// call gozcu_link::begin() in setup() and read the state in loop().
//
//   gozcu_hb  [counter]                                          20 Hz: the MPU is alive
//   gozcu_trk [frame, n, id, cls, az*100, el*100, px*10, tau*100] every processed frame:
//             the most threatening track (n = 0: none); its arrival means perception is fresh
//
// Whole numbers only, so the sketch takes them as int32_t with no float conversion between
// MessagePack and the Arduino side. Both are registered with Bridge.provide_safe(): they run
// between two passes of loop(), so nothing here changes while loop() is reading it.
//
// The two watchdogs (docs/message_contract.md): no heartbeat for MPU_SILENT_MS -> the MPU is
// not answering; no track report for STALE_MS -> perception is stale. Either way closing()
// turns false, and the avoidance already flying goes on until the last τ it was given has run
// out (mcu/avoid.h): losing the MPU in the middle of an avoidance does not turn the aircraft
// back into the intruder's path.
//
// In the sketch:
//   #include "gozcu_link.h"
//   setup():  gozcu_link::begin();        // first; waits for Linux (Bridge.begin(): no timeout)
//             Monitor.begin(115200);       // after it, if the sketch prints to App Lab
//   loop():   const uint32_t now = millis();
//             closing_track = gozcu_link::closing(now);
//             closing_tau = gozcu_link::closing_tau(now);
//             // safe mode when !gozcu_link::mpu_alive(now) or !gozcu_link::fresh(now)
#pragma once

#include <stdint.h>

#include <Arduino_RouterBridge.h>

namespace gozcu_link {

constexpr uint32_t MPU_SILENT_MS = 150;  // the MPU sends a heartbeat every 50 ms
constexpr uint32_t STALE_MS = 350;       // perception reports every 100-170 ms on the board

struct Track {
  int32_t frame = -1;
  int32_t n = 0;    // tracks in the frame; 0: none, the rest is meaningless
  int32_t id = 0;   // Tk_ID
  int32_t cls = 0;  // Tk_CLS: 0 unknown, 1 aircraft, 2 drone, 3 bird
  float az_deg = 0, el_deg = 0, px = 0;
  float tau_s = -1;  // Tk_TAU: > 0 closing, -1 not closing, -2 unknown
};

inline Track track;  // the newest report
inline uint32_t hb_ms = 0, trk_ms = 0;
inline uint32_t hb_count = 0, trk_count = 0;
inline bool heard_hb = false, heard_trk = false;
inline bool registered = false;  // the router took both names (begin() returned true)

inline void on_hb(int32_t) {
  hb_ms = millis();
  heard_hb = true;
  hb_count++;
}

inline void on_trk(int32_t frame, int32_t n, int32_t id, int32_t cls, int32_t az100,
                   int32_t el100, int32_t px10, int32_t tau100) {
  track.frame = frame;
  track.n = n;
  track.id = id;
  track.cls = cls;
  track.az_deg = static_cast<float>(az100) / 100.0f;
  track.el_deg = static_cast<float>(el100) / 100.0f;
  track.px = static_cast<float>(px10) / 10.0f;
  track.tau_s = static_cast<float>(tau100) / 100.0f;
  trk_ms = millis();
  heard_trk = true;
  trk_count++;
}

// Starts the Bridge (unless it already runs) and registers both names; false if the router
// refused one of them. Call it before Monitor.begin(): Bridge.begin() sets up its mutexes
// again even when the Bridge already runs (Arduino_RouterBridge 0.4.4), so call it only once.
inline bool begin() {
  if (!Bridge) Bridge.begin();
  const bool hb = Bridge.provide_safe("gozcu_hb", on_hb);
  const bool trk = Bridge.provide_safe("gozcu_trk", on_trk);
  registered = hb && trk;
  return registered;
}

// Signed differences: right across millis() wrapping.
inline bool mpu_alive(uint32_t now_ms) {
  return heard_hb && static_cast<int32_t>(now_ms - hb_ms) < static_cast<int32_t>(MPU_SILENT_MS);
}

inline bool fresh(uint32_t now_ms) {
  return heard_trk && static_cast<int32_t>(now_ms - trk_ms) < static_cast<int32_t>(STALE_MS);
}

// A track is closing now, and the MPU and perception are both alive.
inline bool closing(uint32_t now_ms) {
  return mpu_alive(now_ms) && fresh(now_ms) && track.n > 0 && track.tau_s > 0;
}

// Its Tk_TAU for avoider.loop(), -1 when none is closing.
inline float closing_tau(uint32_t now_ms) { return closing(now_ms) ? track.tau_s : -1.0f; }

}  // namespace gozcu_link
