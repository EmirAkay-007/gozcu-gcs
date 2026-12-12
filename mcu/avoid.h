// Gözcü's avoidance on the MCU: tools/avoid.py and the --fly part of tools/fake_gozcu.py
// in C++, value for value (tests/test_avoid_cpp.py checks that), flown in SITL there.
//
// No MAVLink library, no heap, float only (the STM32U585 has a single-precision FPU):
// positions stay in degrees x 1e7 as GLOBAL_POSITION_INT gives them, and only the offset
// to the avoidance point is worked out in floats. The caller reads the autopilot's
// messages into a Vehicle, and sends the commands Avoider asks for with whatever MAVLink
// code it has; docs/message_contract.md, "Gözcü -> autopilot", says what goes in them.
//
// In the loop, about every 50 ms:
//
//   Send s = avoider.loop(threat, tau, vehicle, millis());
//   if (s == Send::REPOSITION) send_reposition(avoider.target());
//   if (s == Send::SET_MODE)   send_set_mode(avoider.previous_mode());
//
// and avoider.begin(...) once the proposal is approved (or at once in AUTO mode),
// avoider.ack(...) for every COMMAND_ACK from the autopilot. See example.ino.
#pragma once

#include <stdint.h>

namespace gozcu {

// G_MNVR and G_WHY, as docs/message_contract.md defines them
enum Manoeuvre : uint8_t { NONE = 0, CLIMB = 1, DESCEND = 2, LEFT = 3, RIGHT = 4 };
enum Why : uint8_t { WHY_NONE = 0, WHY_ENVELOPE = 1, WHY_MIN_ALT = 2, WHY_SPEED = 3, WHY_INHIBIT = 4 };

constexpr float HEAD_ON_DEG = 5.0f;
constexpr float VERTICAL_MARGIN_DEG = 3.0f;  // |EL| must beat |AZ| by this to move vertically
constexpr float TURN_DEG = 60.0f;
constexpr float LEAD_M = 400.0f;
constexpr float DALT_M = 40.0f;
constexpr float LOITER_RADIUS_M = 80.0f;
constexpr float MIN_ALT_M = 30.0f;  // above home: never send the aircraft lower
constexpr float MIN_CLIMB_AIRSPEED = 12.0f;  // m/s
constexpr float MAX_ROLL_DEG = 45.0f;
constexpr float MAX_PITCH_DEG = 25.0f;
constexpr uint32_t CLEAR_HOLD_MS = 1000;  // after the threat has passed (see Avoidance)
constexpr uint32_t MAX_MS = 20000;
constexpr uint32_t ACK_WAIT_MS = 1000;
constexpr uint8_t SENDS = 3;  // tries for a command the autopilot does not acknowledge
constexpr uint32_t PLANE_GUIDED = 15;  // ArduPlane custom_mode numbers; AUTO is 10

// MAVLink numbers, for a sketch without the MAVLink headers (named apart from theirs)
constexpr uint16_t CMD_DO_REPOSITION = 192;
constexpr uint16_t CMD_DO_SET_MODE = 176;
constexpr uint8_t FRAME_GLOBAL_RELATIVE_ALT_INT = 6;
constexpr uint32_t REPOSITION_FLAGS_CHANGE_MODE = 1;
constexpr uint8_t MODE_FLAG_CUSTOM_MODE_ENABLED = 1;
constexpr uint8_t RESULT_ACCEPTED = 0;

// What the MCU knows of the aircraft, from the autopilot's messages
struct Vehicle {
  int32_t lat_e7 = 0, lon_e7 = 0;  // GLOBAL_POSITION_INT.lat, .lon
  float rel_alt_m = 0;             // GLOBAL_POSITION_INT.relative_alt / 1000
  float heading_deg = 0;           // GLOBAL_POSITION_INT.hdg / 100 (skip 65535: unknown)
  float airspeed = 0;              // VFR_HUD.airspeed, m/s
  float roll_deg = 0, pitch_deg = 0;  // ATTITUDE.roll, .pitch, in degrees
  uint32_t mode = 0;               // HEARTBEAT.custom_mode, from (1, 1)
};

struct Target {
  int32_t lat_e7, lon_e7;  // COMMAND_INT x, y
  float rel_alt_m;         // COMMAND_INT z
};

Manoeuvre choose(float az_deg, float el_deg);
Why refuse(Manoeuvre m, const Vehicle& v, bool switch_armed);
Target destination(Manoeuvre m, const Vehicle& v);

// One avoidance, as tools/avoid.py's Avoidance. It ends CLEAR_HOLD_MS after the threat has
// passed: no track closing AND the last Tk_TAU seen has run out. Not just when the track is
// gone: the turn takes the intruder out of the camera's view long before it goes by.
enum class End : uint8_t { GOING, CLEAR, TIMEOUT, PILOT };

class Avoidance {
 public:
  void start(Manoeuvre m, const Vehicle& v, uint32_t guided_mode, uint32_t now_ms);
  // threat: a track is closing now (Tk_TAU > 0); tau_s: its Tk_TAU (<= 0: none)
  End update(bool threat, float tau_s, uint32_t mode, uint32_t now_ms);
  Manoeuvre manoeuvre = NONE;
  uint32_t previous_mode = 0;
  Target target{0, 0, 0};

 private:
  uint32_t guided_mode_ = PLANE_GUIDED, started_ = 0, last_threat_ = 0;
  uint32_t passes_ = 0;  // when the closing track is due to have gone by (last Tk_TAU)
  bool in_guided_ = false;
};

// The whole flow: start, the commands and their retries, the end
enum class Send : uint8_t { NOTHING, REPOSITION, SET_MODE };

class Avoider {
 public:
  // The proposal was approved: fly m from where v is. The next loop() sends REPOSITION.
  void begin(Manoeuvre m, const Vehicle& v, uint32_t now_ms);
  // Every loop. threat: a track is closing (Tk_TAU > 0); tau_s: that track's Tk_TAU, s
  // (-1 or -2 when none is closing).
  Send loop(bool threat, float tau_s, const Vehicle& v, uint32_t now_ms);
  // Every COMMAND_ACK from (1, 1).
  void ack(uint16_t command, uint8_t result);

  bool active() const { return active_; }  // in GUIDED for an avoidance: the direction LED on
  Manoeuvre manoeuvre() const { return a_.manoeuvre; }
  const Target& target() const { return a_.target; }
  uint32_t previous_mode() const { return a_.previous_mode; }
  End last_end() const { return last_end_; }   // how the last avoidance ended
  uint8_t last_result() const { return last_result_; }  // the autopilot's MAV_RESULT, 255: none
  bool gave_up() const { return gave_up_; }    // a command had no answer after SENDS tries
  uint8_t tries() const { return tries_; }     // 0 first send, 1.. resends: COMMAND_LONG confirmation

 private:
  Send want(uint16_t command, uint32_t now_ms);
  Avoidance a_;
  bool active_ = false, starting_ = false, gave_up_ = false;
  End last_end_ = End::GOING;
  uint16_t pending_ = 0;  // command awaiting its ACK, 0: none
  uint8_t tries_ = 0, last_result_ = 255;
  uint32_t sent_ms_ = 0;
};

}  // namespace gozcu
