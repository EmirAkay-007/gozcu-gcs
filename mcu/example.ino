// How the MCU sketch uses avoid.h: a guide to copy from, not a sketch to flash as it is.
// It has only the avoidance; the MCU's contract messages (G_STATE, G_PROP, the tracks ...)
// stay in the sketch that already sends them, and the places to join the two are marked
// "YOUR SKETCH". tests/test_avoid_cpp.py compiles it on the computer, with stand-ins for
// the Arduino calls, against the MAVLink C headers (c_library_v2, common.xml).
//
// Needs: avoid.h and avoid.cpp next to the sketch, and the MAVLink C library.
// Serial1 (D0/D1) is the autopilot link, 115200 baud, as in the bench tests.
#include <common/mavlink.h>

#include "avoid.h"

using namespace gozcu;

constexpr uint8_t SYSID = 1, COMPID = 191;  // Gözcü, as the contract says
constexpr uint8_t AP_SYSID = 1, AP_COMPID = 1;  // the autopilot
// The five LEDs on the breadboard (agreed 12 Dec 2026): four corners and one in the middle.
// A manoeuvre lights the edge it goes towards: climb the top pair (D6+D7), descend the bottom
// pair (D9+D10), turn left the left pair (D6+D9), turn right the right pair (D7+D10); the
// middle one (D8) shows a refusal. The rest of the board, in the rest of the sketch: the
// ARM/INHIBIT switch on D3 (INPUT_PULLUP, LOW = ARM), the safe-mode LED on D5 (HIGH while
// !gozcu_link::mpu_alive(now) || !gozcu_link::fresh(now)).
constexpr int LED_TOP_LEFT = 6, LED_TOP_RIGHT = 7, LED_REFUSED = 8;
constexpr int LED_BOTTOM_LEFT = 9, LED_BOTTOM_RIGHT = 10;
constexpr int CORNER[4] = {LED_TOP_LEFT, LED_TOP_RIGHT, LED_BOTTOM_LEFT, LED_BOTTOM_RIGHT};
// Bit i lights CORNER[i]; indexed by Manoeuvre: NONE, CLIMB, DESCEND, LEFT, RIGHT.
constexpr uint8_t EDGE[5] = {0b0000, 0b0011, 0b1100, 0b0101, 0b1010};
constexpr uint32_t REFUSED_SHOW_MS = 2000;
constexpr uint32_t STEP_MS = 50;

Vehicle vehicle;
Avoider avoider;
bool heard[4] = {false, false, false, false};  // HEARTBEAT, ATTITUDE, GPI, VFR_HUD
bool intervals_asked = false;
uint32_t refused_at = 0, last_step = 0;
bool refused_shown = false;

static void send(mavlink_message_t& msg) {
  uint8_t buf[MAVLINK_MAX_PACKET_LEN];
  const uint16_t len = mavlink_msg_to_send_buffer(buf, &msg);
  Serial1.write(buf, len);
}

static void send_reposition(const Target& t) {
  mavlink_message_t msg;
  mavlink_msg_command_int_pack(SYSID, COMPID, &msg, AP_SYSID, AP_COMPID,
                               MAV_FRAME_GLOBAL_RELATIVE_ALT_INT, MAV_CMD_DO_REPOSITION, 0, 0,
                               -1.0f, (float)MAV_DO_REPOSITION_FLAGS_CHANGE_MODE, LOITER_RADIUS_M,
                               NAN, t.lat_e7, t.lon_e7, t.rel_alt_m);
  send(msg);
}

static void send_set_mode(uint32_t mode, uint8_t tries) {
  mavlink_message_t msg;
  mavlink_msg_command_long_pack(SYSID, COMPID, &msg, AP_SYSID, AP_COMPID, MAV_CMD_DO_SET_MODE,
                                tries, (float)MAV_MODE_FLAG_CUSTOM_MODE_ENABLED, (float)mode, 0, 0,
                                0, 0, 0);
  send(msg);
}

// ATTITUDE at 10 Hz, GLOBAL_POSITION_INT and VFR_HUD at 5 Hz, on this port
static void request_intervals() {
  const uint16_t ids[3] = {MAVLINK_MSG_ID_ATTITUDE, MAVLINK_MSG_ID_GLOBAL_POSITION_INT,
                           MAVLINK_MSG_ID_VFR_HUD};
  const float hz[3] = {10, 5, 5};
  for (int i = 0; i < 3; i++) {
    mavlink_message_t msg;
    mavlink_msg_command_long_pack(SYSID, COMPID, &msg, AP_SYSID, AP_COMPID,
                                  MAV_CMD_SET_MESSAGE_INTERVAL, 0, ids[i], 1e6f / hz[i], 0, 0, 0,
                                  0, 0);
    send(msg);
  }
}

static bool vehicle_known() { return heard[0] && heard[1] && heard[2] && heard[3]; }

static void on_message(const mavlink_message_t& msg) {
  if (msg.sysid != AP_SYSID || msg.compid != AP_COMPID) return;  // the GCS's own go elsewhere
  switch (msg.msgid) {
    case MAVLINK_MSG_ID_HEARTBEAT: {
      mavlink_heartbeat_t hb;
      mavlink_msg_heartbeat_decode(&msg, &hb);
      vehicle.mode = hb.custom_mode;
      heard[0] = true;
      break;
    }
    case MAVLINK_MSG_ID_ATTITUDE: {
      mavlink_attitude_t a;
      mavlink_msg_attitude_decode(&msg, &a);
      vehicle.roll_deg = a.roll * 57.29578f;
      vehicle.pitch_deg = a.pitch * 57.29578f;
      heard[1] = true;
      break;
    }
    case MAVLINK_MSG_ID_GLOBAL_POSITION_INT: {
      mavlink_global_position_int_t p;
      mavlink_msg_global_position_int_decode(&msg, &p);
      vehicle.lat_e7 = p.lat;
      vehicle.lon_e7 = p.lon;
      vehicle.rel_alt_m = p.relative_alt / 1000.0f;
      if (p.hdg != UINT16_MAX) vehicle.heading_deg = p.hdg / 100.0f;
      heard[2] = true;
      break;
    }
    case MAVLINK_MSG_ID_VFR_HUD: {
      mavlink_vfr_hud_t h;
      mavlink_msg_vfr_hud_decode(&msg, &h);
      vehicle.airspeed = h.airspeed;
      heard[3] = true;
      break;
    }
    case MAVLINK_MSG_ID_COMMAND_ACK: {
      mavlink_command_ack_t ack;
      mavlink_msg_command_ack_decode(&msg, &ack);
      avoider.ack(ack.command, ack.result);
      break;
    }
  }
}

// YOUR SKETCH: call this where a proposal is made, with the most threatening track's
// Tk_AZ and Tk_EL. It returns G_WHY (0: may fly) and sets the manoeuvre for G_MNVR.
uint8_t propose(float az_deg, float el_deg, bool switch_armed, Manoeuvre* manoeuvre) {
  *manoeuvre = choose(az_deg, el_deg);
  const Why why = vehicle_known() ? refuse(*manoeuvre, vehicle, switch_armed) : WHY_ENVELOPE;
  if (why != WHY_NONE) {
    refused_at = millis();
    refused_shown = true;
  }
  return why;
}

// YOUR SKETCH: call this when the proposal is approved (in AUTO mode: right after propose).
void approved(Manoeuvre manoeuvre) { avoider.begin(manoeuvre, vehicle, millis()); }

// YOUR SKETCH: set from the MPU's report: true while a confirmed track is closing (Tk_TAU > 0),
// and that track's Tk_TAU (-1 when none is closing). With gozcu_link.h, every loop:
// closing_track = gozcu_link::closing(now); closing_tau = gozcu_link::closing_tau(now); The avoidance keeps going until that τ
// has run out, even once the track has gone out of the camera's view.
bool closing_track = false;
float closing_tau = -1.0f;

static void show_leds(uint32_t now) {
  const uint8_t lit = avoider.active() ? EDGE[avoider.manoeuvre()] : 0;
  for (int i = 0; i < 4; i++) digitalWrite(CORNER[i], (lit >> i) & 1 ? HIGH : LOW);
  if (refused_shown && now - refused_at >= REFUSED_SHOW_MS) refused_shown = false;
  digitalWrite(LED_REFUSED, refused_shown ? HIGH : LOW);
}

void setup() {
  Serial1.begin(115200);
  for (int i = 0; i < 4; i++) pinMode(CORNER[i], OUTPUT);
  pinMode(LED_REFUSED, OUTPUT);
}

void loop() {
  mavlink_message_t msg;
  mavlink_status_t status;
  while (Serial1.available() > 0) {
    if (mavlink_parse_char(MAVLINK_COMM_0, (uint8_t)Serial1.read(), &msg, &status)) {
      on_message(msg);
    }
  }
  const uint32_t now = millis();
  if (now - last_step < STEP_MS) return;
  last_step = now;
  if (!intervals_asked && heard[0]) {  // once the autopilot is heard
    intervals_asked = true;
    request_intervals();
  }
  switch (avoider.loop(closing_track, closing_tau, vehicle, now)) {
    case Send::REPOSITION:
      send_reposition(avoider.target());
      break;
    case Send::SET_MODE:
      send_set_mode(avoider.previous_mode(), avoider.tries());
      break;
    case Send::NOTHING:
      break;
  }
  show_leds(now);
  // YOUR SKETCH: G_STATE is AVOID while avoider.active(); after avoider.last_end() is
  // End::CLEAR, CLEAR_OF_CONFLICT for 5 s; the texts as tools/fake_gozcu.py --fly sends them.
}
