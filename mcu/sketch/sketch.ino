// Gözcü MCU (STM32U585, UNO Q): the MPU's reports over the Bridge (gozcu_link.h), the
// decision, the avoidance flown through the one MAVLink link to the autopilot, and the
// ground station's view of all of it (docs/message_contract.md).
//
//   MPU (perception.py --out bridge / bridge_out.py) --gozcu_hb, gozcu_trk--> gozcu_link.h
//   this sketch --Serial1 (D0/D1, 115200)--> mavlink-router --> autopilot (SITL), GCS
//
// Safe mode (D5 HIGH) while the MPU's heartbeat (150 ms) or its track reports (350 ms) are
// missing. A track closing with tau <= 10 s gets one proposal; if the MCU allows it, the
// avoidance starts at once: contract v1 runs in AUTO mode only (G_MODE 2), there is no
// operator approval in this sketch. The ground station gets the contract's heartbeat, its
// status and proposal values (G_*) and its event texts; not yet the tracks (Tk_*).
//
// Files: this one, and next to it in the App Lab sketch folder avoid.h, avoid.cpp and
// gozcu_link.h, copied from gozcu-gcs/mcu (mcu/README.md).
// Libraries: MAVLink (okalachev), Arduino_RouterBridge.
#include <Arduino_RouterBridge.h>
#include <MAVLink.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

#include "avoid.h"
#include "gozcu_link.h"

using namespace gozcu;

constexpr uint8_t SYSID = 1, COMPID = 191;      // Gözcü
constexpr uint8_t AP_SYSID = 1, AP_COMPID = 1;  // the autopilot

// Pins, as wired
constexpr int PIN_ARM = 3;  // switch to GND, INPUT_PULLUP: LOW = ARM
constexpr int PIN_WDT = 5;  // HIGH = safe mode: the MPU or its perception is silent
constexpr int TL = 6, TR = 7, MID = 8, BL = 9, BR = 10;  // LEDs: corners and the middle

constexpr uint32_t STEP_MS = 50;
constexpr float PROPOSE_TAU_S = 10.0f;     // propose when a closing track's tau is this low
constexpr uint32_t REFUSED_SHOW_MS = 2000; // the middle LED after a refusal
constexpr uint32_t REFUSED_RETRY_MS = 2000;// a refused track may be proposed again after this
constexpr uint32_t STREAM_LOST_MS = 1000;  // the autopilot's data older than this: unknown

// The contract's values (docs/message_contract.md), timed as tools/fake_gozcu.py sends them
constexpr int32_t CONTRACT_VERSION = 1;
constexpr int32_t G_CLEAR = 0, G_ADVISORY = 1, G_AVOID = 2, G_CLEAR_OF_CONFLICT = 3;
constexpr int32_t G_MODE_AUTO = 2;
constexpr int32_t G_DEC_APPROVED = 1, G_DEC_REFUSED = 2;
constexpr int32_t FAULT_MPU = 1, FAULT_STALE = 2;
constexpr float ADVISORY_TAU_S = 15.0f;        // a closing track this near is an advisory
constexpr uint32_t CLEAR_OF_CONFLICT_MS = 3000;// after an avoidance ends
constexpr uint32_t STATUS_MS = 500;            // 2 Hz, and at once on a change
constexpr uint32_t PROPOSAL_KEEP_MS = 5000;    // a decided proposal stays in the status
constexpr uint16_t GOZCU_COMMAND = 31010;      // MAV_CMD_USER_1, the GCS's commands to us

// ---- the autopilot ----
Vehicle vehicle;
Avoider avoider;
uint32_t heard_at[4] = {0, 0, 0, 0};  // HEARTBEAT, ATTITUDE, GLOBAL_POSITION_INT, VFR_HUD
bool heard[4] = {false, false, false, false};
uint32_t intervals_at = 0;
bool intervals_asked = false;

static void on_message(const mavlink_message_t& msg, uint32_t now);

// Reads whatever the autopilot has sent; also called between outgoing messages, so that a
// long burst of them does not let the receive buffer overflow. Not re-entered: a reply sent
// while handling a message does not start reading again.
static void pump() {
  static mavlink_message_t msg;
  static mavlink_status_t status;
  static bool pumping = false;
  if (pumping) return;
  pumping = true;
  while (Serial1.available() > 0) {
    if (mavlink_parse_char(MAVLINK_COMM_0, (uint8_t)Serial1.read(), &msg, &status)) {
      on_message(msg, millis());
    }
  }
  pumping = false;
}

static void send(mavlink_message_t& msg) {
  uint8_t buf[MAVLINK_MAX_PACKET_LEN];
  const uint16_t len = mavlink_msg_to_send_buffer(buf, &msg);
  Serial1.write(buf, len);
  pump();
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

// The contract's heartbeat: CRITICAL in safe mode, STANDBY on INHIBIT, ACTIVE otherwise
static void send_heartbeat(bool safe, bool armed) {
  mavlink_message_t msg;
  const uint8_t status = safe ? MAV_STATE_CRITICAL : (armed ? MAV_STATE_ACTIVE : MAV_STATE_STANDBY);
  mavlink_msg_heartbeat_pack(SYSID, COMPID, &msg, MAV_TYPE_ONBOARD_CONTROLLER,
                             MAV_AUTOPILOT_INVALID, 0, 0, status);
  send(msg);
}

// ATTITUDE at 10 Hz, GLOBAL_POSITION_INT and VFR_HUD at 5 Hz, on this link
static void request_intervals() {
  const uint16_t ids[3] = {MAVLINK_MSG_ID_ATTITUDE, MAVLINK_MSG_ID_GLOBAL_POSITION_INT,
                           MAVLINK_MSG_ID_VFR_HUD};
  const float interval_us[3] = {100000.0f, 200000.0f, 200000.0f};
  for (int i = 0; i < 3; i++) {
    mavlink_message_t msg;
    mavlink_msg_command_long_pack(SYSID, COMPID, &msg, AP_SYSID, AP_COMPID,
                                  MAV_CMD_SET_MESSAGE_INTERVAL, 0, (float)ids[i], interval_us[i],
                                  0, 0, 0, 0, 0);
    send(msg);
  }
}

static bool fresh(int i, uint32_t now, uint32_t limit) {
  return heard[i] && now - heard_at[i] < limit;
}

static bool vehicle_known(uint32_t now) {
  return fresh(0, now, 3000) && fresh(1, now, STREAM_LOST_MS) && fresh(2, now, STREAM_LOST_MS) &&
         fresh(3, now, STREAM_LOST_MS);
}

// ---- the ground station ----
// NAMED_VALUE_INT copies 10 bytes of the name, so a shorter name goes through a padded copy
static void send_value(const char* name, int32_t value, uint32_t boot_ms) {
  char padded[10] = {0};
  memcpy(padded, name, strnlen(name, sizeof padded));
  mavlink_message_t msg;
  mavlink_msg_named_value_int_pack(SYSID, COMPID, &msg, boot_ms, padded, value);
  send(msg);
}

// One line for the operator's log, at most 50 characters (MAVLink needs no ending zero there)
static void send_text(uint8_t severity, const char* text) {
  char padded[50] = {0};
  memcpy(padded, text, strnlen(text, sizeof padded));
  mavlink_message_t msg;
  mavlink_msg_statustext_pack(SYSID, COMPID, &msg, severity, padded, 0, 0);
  send(msg);
  Monitor.println(text);
}

// The GCS's commands (set mode, approve ...) need operator modes this sketch does not have
static void refuse_command(const mavlink_message_t& in) {
  mavlink_command_long_t c;
  mavlink_msg_command_long_decode(&in, &c);
  if (c.target_component != COMPID || c.command != GOZCU_COMMAND) return;
  mavlink_message_t msg;
  mavlink_msg_command_ack_pack(SYSID, COMPID, &msg, c.command, MAV_RESULT_UNSUPPORTED, 0, 0,
                               in.sysid, in.compid);
  send(msg);
}

static void on_message(const mavlink_message_t& msg, uint32_t now) {
  if (msg.msgid == MAVLINK_MSG_ID_COMMAND_LONG && msg.sysid != AP_SYSID) {
    refuse_command(msg);
    return;
  }
  if (msg.sysid != AP_SYSID || msg.compid != AP_COMPID) return;
  switch (msg.msgid) {
    case MAVLINK_MSG_ID_HEARTBEAT: {
      mavlink_heartbeat_t hb;
      mavlink_msg_heartbeat_decode(&msg, &hb);
      vehicle.mode = hb.custom_mode;
      heard[0] = true;
      heard_at[0] = now;
      break;
    }
    case MAVLINK_MSG_ID_ATTITUDE: {
      mavlink_attitude_t a;
      mavlink_msg_attitude_decode(&msg, &a);
      vehicle.roll_deg = a.roll * 57.29578f;
      vehicle.pitch_deg = a.pitch * 57.29578f;
      heard[1] = true;
      heard_at[1] = now;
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
      heard_at[2] = now;
      break;
    }
    case MAVLINK_MSG_ID_VFR_HUD: {
      mavlink_vfr_hud_t h;
      mavlink_msg_vfr_hud_decode(&msg, &h);
      vehicle.airspeed = h.airspeed;
      heard[3] = true;
      heard_at[3] = now;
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

// ---- the decision ----
// A track id once flown (or refused by the operator, later) gets no second proposal; a
// refusal by the MCU (envelope, switch ...) may be retried after REFUSED_RETRY_MS.
constexpr int DECIDED_N = 8;
int decided[DECIDED_N] = {0};
int decided_next = 0;
uint32_t retry_at = 0;
uint32_t refused_at = 0;
bool refused_shown = false;
bool was_safe = true;

// What the ground station is told
int32_t proposal_id = 0;  // counts up from 1; 0 none yet
int32_t proposal_mnvr = 0, proposal_dec = 0, proposal_why = 0;
uint32_t proposal_at = 0;
int32_t g_state = G_CLEAR;
uint32_t clear_until = 0;
bool clear_pending = false;
int32_t watchdog_trips = 0;

static bool is_decided(int id) {
  for (int i = 0; i < DECIDED_N; i++) {
    if (decided[i] == id) return true;
  }
  return false;
}

static void set_leds(bool tl, bool tr, bool mid, bool bl, bool br) {
  digitalWrite(TL, tl ? HIGH : LOW);
  digitalWrite(TR, tr ? HIGH : LOW);
  digitalWrite(MID, mid ? HIGH : LOW);
  digitalWrite(BL, bl ? HIGH : LOW);
  digitalWrite(BR, br ? HIGH : LOW);
}

// The lit edge is the way out: climb = top, descend = bottom, left / right = that side;
// the middle = refused.
static void show_leds(uint32_t now) {
  if (refused_shown && now - refused_at >= REFUSED_SHOW_MS) refused_shown = false;
  const Manoeuvre m = avoider.active() ? avoider.manoeuvre() : NONE;
  set_leds(m == CLIMB || m == LEFT, m == CLIMB || m == RIGHT, refused_shown,
           m == DESCEND || m == LEFT, m == DESCEND || m == RIGHT);
}

static const char* name(Manoeuvre m) {
  switch (m) {
    case CLIMB: return "TIRMAN";
    case DESCEND: return "ALCAL";
    case LEFT: return "SOL";
    case RIGHT: return "SAG";
    default: return "-";
  }
}

// The words tools/fake_gozcu.py uses, so the operator's log reads the same
static const char* noun(Manoeuvre m) {
  switch (m) {
    case CLIMB: return "climb";
    case DESCEND: return "descend";
    case LEFT: return "turn left";
    case RIGHT: return "turn right";
    default: return "none";
  }
}

static const char* verb(int32_t m) {
  switch (m) {
    case CLIMB: return "climbing";
    case DESCEND: return "descending";
    case LEFT: return "turning left";
    case RIGHT: return "turning right";
    default: return "avoiding";
  }
}

static const char* reason(Why why) {
  switch (why) {
    case WHY_ENVELOPE: return "outside the flight envelope";
    case WHY_MIN_ALT: return "below minimum altitude";
    case WHY_SPEED: return "too slow to climb";
    case WHY_INHIBIT: return "switch on INHIBIT";
    default: return "-";
  }
}

static const char* plane_mode(uint32_t mode) {
  switch (mode) {
    case 0: return "MANUAL";
    case 5: return "FBWA";
    case 6: return "FBWB";
    case 10: return "AUTO";
    case 11: return "RTL";
    case 12: return "LOITER";
    case 15: return "GUIDED";
    default: return "the previous mode";
  }
}

static const char* kind(int32_t cls) {
  switch (cls) {
    case 1: return "aircraft";
    case 2: return "drone";
    case 3: return "bird";
    default: return "object";
  }
}

// tau with one decimal, without printf's float support (not every core has it)
static void tau_text(char* out, size_t size, float tau_s) {
  const int tenths = static_cast<int>(lroundf(tau_s * 10.0f)) % 10000;  // tau > 0 here
  snprintf(out, size, "%d.%d", tenths / 10, tenths % 10);
}

static void announce_state(int32_t state) {
  char line[51];  // 50 characters, the most STATUSTEXT holds
  if (state == G_ADVISORY) {
    const gozcu_link::Track& trk = gozcu_link::track;
    char tau[12];
    tau_text(tau, sizeof tau, trk.tau_s);
    snprintf(line, sizeof line, "ADVISORY: track %ld %s, tau %s s", (long)trk.id, kind(trk.cls),
             tau);
    send_text(MAV_SEVERITY_WARNING, line);
  } else if (state == G_AVOID) {
    snprintf(line, sizeof line, "AVOID: %s (proposal %ld)", verb(proposal_mnvr),
             (long)proposal_id);
    send_text(MAV_SEVERITY_CRITICAL, line);
  } else if (state == G_CLEAR_OF_CONFLICT) {
    send_text(MAV_SEVERITY_NOTICE, "Clear of conflict");
  }
}

// G_* status: every STATUS_MS, and at once when something in it changed
static void send_status(uint32_t now, bool armed, int32_t faults, int32_t target) {
  const uint32_t mpu_ms = gozcu_link::heard_hb ? now - gozcu_link::hb_ms : now;
  const uint32_t page_ms = gozcu_link::heard_trk ? now - gozcu_link::trk_ms : now;
  send_value("G_VER", CONTRACT_VERSION, now);
  send_value("G_STATE", g_state, now);
  send_value("G_MODE", G_MODE_AUTO, now);
  send_value("G_ARM", armed ? 1 : 0, now);
  send_value("G_PERC", gozcu_link::fresh(now) ? 1 : 0, now);
  send_value("G_FAULT", faults, now);
  send_value("G_WDT", watchdog_trips, now);
  send_value("G_MPU_MS", (int32_t)mpu_ms, now);
  send_value("G_PAGE_MS", (int32_t)page_ms, now);
  send_value("G_TGT_ID", target, now);
  if (proposal_id > 0 && now - proposal_at < PROPOSAL_KEEP_MS) {
    send_value("G_MNVR", proposal_mnvr, now);
    send_value("G_DEC", proposal_dec, now);
    send_value("G_WHY", proposal_why, now);
    send_value("G_TTL_MS", 0, now);  // AUTO: decided at once, nothing waits for the operator
    send_value("G_PROP", proposal_id, now);
  } else {
    send_value("G_PROP", 0, now);
  }
}

void setup() {
  pinMode(PIN_ARM, INPUT_PULLUP);
  pinMode(PIN_WDT, OUTPUT);
  digitalWrite(PIN_WDT, HIGH);  // safe until the MPU is heard
  const int leds[5] = {TL, TR, MID, BL, BR};
  for (int i = 0; i < 5; i++) pinMode(leds[i], OUTPUT);
  Serial1.begin(115200);
  const bool link = gozcu_link::begin();  // first: starts the Bridge once, registers the names
  Monitor.begin(115200);
  Monitor.println(link ? "gozcu mcu basladi" : "gozcu mcu basladi, ama Bridge kaydi basarisiz");
}

void loop() {
  static uint32_t last_step = 0, last_beat = 0, last_log = 0, last_status = 0;
  static uint32_t trk_logged = 0, hb_logged = 0;
  static bool was_active = false;
  static int32_t sent_state = -1, sent_faults = -1, sent_proposal = -1, sent_armed = -1;
  pump();
  const uint32_t now = millis();
  if (now - last_step < STEP_MS) return;
  last_step = now;

  // The autopilot's streams: asked for when it is heard, and again while they do not come
  if (fresh(0, now, 3000) && !(fresh(1, now, STREAM_LOST_MS) && fresh(2, now, STREAM_LOST_MS)) &&
      (!intervals_asked || now - intervals_at >= 5000)) {
    intervals_asked = true;
    intervals_at = now;
    request_intervals();
  }

  // The MPU: its track, or safe mode when it or its perception is silent
  const gozcu_link::Track& trk = gozcu_link::track;
  const bool alive = gozcu_link::mpu_alive(now);
  const bool safe = !alive || !gozcu_link::fresh(now);
  const int32_t faults = safe ? (alive ? FAULT_STALE : FAULT_MPU) : 0;
  digitalWrite(PIN_WDT, safe ? HIGH : LOW);
  if (safe != was_safe) {
    Monitor.println(safe ? (alive ? "GUVENLI MOD: algi verisi bayat"
                                  : "GUVENLI MOD: MPU yanit vermiyor")
                         : "MPU verisi geliyor");
    if (safe) {
      watchdog_trips++;
      send_text(MAV_SEVERITY_CRITICAL, alive ? "Safe mode: perception stale" : "Safe mode: MPU silent");
    } else {
      // the first data after boot is not the end of a fault
      if (watchdog_trips > 0) send_text(MAV_SEVERITY_NOTICE, "Safe mode over");
      // the MPU is back, perhaps restarted: its track ids start again from 1
      for (int i = 0; i < DECIDED_N; i++) decided[i] = 0;
    }
    was_safe = safe;
  }
  const bool closing_track = gozcu_link::closing(now);
  const float closing_tau = gozcu_link::closing_tau(now);
  const bool armed = digitalRead(PIN_ARM) == LOW;

  // A proposal, decided at once: one per track id, none while an avoidance is flying. A
  // refused one is tried again every REFUSED_RETRY_MS (the switch may go to ARM); the ground
  // station hears of a retry only when its answer differs from the last one.
  static int32_t refused_id = 0;
  static Why refused_why = WHY_NONE;
  if (closing_track && trk.tau_s <= PROPOSE_TAU_S && !avoider.active() && !is_decided(trk.id) &&
      (int32_t)(now - retry_at) >= 0) {
    const Manoeuvre m = choose(trk.az_deg, trk.el_deg);
    const Why why = vehicle_known(now) ? refuse(m, vehicle, armed) : WHY_ENVELOPE;
    const bool same_refusal = why != WHY_NONE && trk.id == refused_id && why == refused_why;
    refused_id = why != WHY_NONE ? trk.id : 0;
    refused_why = why;
    if (!same_refusal) proposal_id++;
    if (!same_refusal) proposal_at = now;
    proposal_mnvr = m;
    proposal_why = why;
    proposal_dec = why == WHY_NONE ? G_DEC_APPROVED : G_DEC_REFUSED;
    char line[51];  // 50 characters, the most STATUSTEXT holds
    if (why == WHY_NONE) {
      decided[decided_next] = trk.id;
      decided_next = (decided_next + 1) % DECIDED_N;
      avoider.begin(m, vehicle, now);
      Monitor.print("KACINMA iz ");
      Monitor.print(trk.id);
      Monitor.print(" tau ");
      Monitor.print(trk.tau_s);
      Monitor.print(" -> ");
      Monitor.println(name(m));
      snprintf(line, sizeof line, "Proposal %ld: %s, executing", (long)proposal_id, noun(m));
    } else {
      retry_at = now + REFUSED_RETRY_MS;
      refused_at = now;
      refused_shown = true;
      Monitor.print("RET iz ");
      Monitor.print(trk.id);
      Monitor.print(" neden ");
      Monitor.println((int)why);  // 1 zarf/veri yok, 2 min irtifa, 3 hiz, 4 INHIBIT
      snprintf(line, sizeof line, "Proposal %ld refused: %s", (long)proposal_id, reason(why));
    }
    if (!same_refusal) send_text(MAV_SEVERITY_WARNING, line);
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
  if (was_active && !avoider.active()) {
    static const char* const ends[4] = {"-", "TEHDIT GECTI", "ZAMAN ASIMI", "PILOT ALDI"};
    Monitor.print("KACINMA BITTI: ");
    Monitor.println(ends[(int)avoider.last_end()]);
    char line[51];  // 50 characters, the most STATUSTEXT holds
    const End end = avoider.last_end();
    if (end == End::PILOT) {
      send_text(MAV_SEVERITY_WARNING, "Avoidance ended: the pilot changed the mode");
    } else {
      snprintf(line, sizeof line, "%s, back to %s",
               end == End::TIMEOUT ? "Avoidance timed out" : "Avoidance over",
               plane_mode(avoider.previous_mode()));
      send_text(MAV_SEVERITY_NOTICE, line);
      clear_until = now + CLEAR_OF_CONFLICT_MS;
      clear_pending = true;
    }
    if (avoider.gave_up()) send_text(MAV_SEVERITY_WARNING, "Autopilot did not answer");
  }
  was_active = avoider.active();
  show_leds(now);

  // The threat state, as the ground station shows it
  if (clear_pending && (int32_t)(now - clear_until) >= 0) clear_pending = false;
  int32_t state = G_CLEAR;
  if (avoider.active()) {
    state = G_AVOID;
  } else if (clear_pending) {
    state = G_CLEAR_OF_CONFLICT;
  } else if (closing_track && closing_tau <= ADVISORY_TAU_S) {
    state = G_ADVISORY;
  }
  if (state != g_state) {
    g_state = state;
    announce_state(state);
  }
  const int32_t target = closing_track ? trk.id : 0;

  const int32_t armed_now = armed ? 1 : 0;
  if (now - last_status >= STATUS_MS || g_state != sent_state || faults != sent_faults ||
      proposal_id != sent_proposal || armed_now != sent_armed) {
    last_status = now;
    sent_state = g_state;
    sent_faults = faults;
    sent_proposal = proposal_id;
    sent_armed = armed_now;
    send_status(now, armed, faults, target);
  }
  if (now - last_beat >= 1000) {
    last_beat = now;
    send_heartbeat(safe, armed);
  }
  if (now - last_log >= 5000) {  // one line every 5 s: is everything arriving?
    last_log = now;
    Monitor.print("hb/s ");
    Monitor.print((gozcu_link::hb_count - hb_logged) / 5.0f);
    Monitor.print(" iz/s ");
    Monitor.print((gozcu_link::trk_count - trk_logged) / 5.0f);
    Monitor.print(" otopilot ");
    Monitor.print(vehicle_known(now) ? "var" : "YOK");
    Monitor.print(" ARM ");
    Monitor.println(armed ? "acik" : "kapali");
    hb_logged = gozcu_link::hb_count;
    trk_logged = gozcu_link::trk_count;
  }
}
