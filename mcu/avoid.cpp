// See avoid.h. Kept line for line with tools/avoid.py and fake_gozcu.py's --fly part.
#include "avoid.h"

#include <math.h>

namespace gozcu {

namespace {
constexpr float EARTH_R = 6371000.0f;
constexpr float DEG = 0.017453292519943295f;  // radians per degree
}  // namespace

Manoeuvre choose(float az, float el) {
  if (fabsf(el) > fabsf(az) + VERTICAL_MARGIN_DEG && fabsf(el) > HEAD_ON_DEG) {
    return el > 0 ? DESCEND : CLIMB;  // from above: down; from below: up
  }
  if (fabsf(az) <= HEAD_ON_DEG) return RIGHT;  // head-on: right, as aircraft do
  return az < 0 ? RIGHT : LEFT;                // away from the side it is on
}

Why refuse(Manoeuvre m, const Vehicle& v, bool switch_armed) {
  if (!switch_armed) return WHY_INHIBIT;
  if (fabsf(v.roll_deg) > MAX_ROLL_DEG || fabsf(v.pitch_deg) > MAX_PITCH_DEG) return WHY_ENVELOPE;
  if (m == DESCEND && v.rel_alt_m - DALT_M < MIN_ALT_M) return WHY_MIN_ALT;
  if (m == CLIMB && v.airspeed < MIN_CLIMB_AIRSPEED) return WHY_SPEED;
  return WHY_NONE;
}

Target destination(Manoeuvre m, const Vehicle& v) {
  float bearing = v.heading_deg, alt = v.rel_alt_m;
  if (m == RIGHT) bearing += TURN_DEG;
  if (m == LEFT) bearing -= TURN_DEG;
  if (m == CLIMB) alt += DALT_M;
  if (m == DESCEND) alt -= DALT_M;
  const float b = bearing * DEG;
  const float lat = static_cast<float>(v.lat_e7) * 1e-7f * DEG;
  const float dlat_deg = LEAD_M * cosf(b) / EARTH_R / DEG;
  const float dlon_deg = LEAD_M * sinf(b) / (EARTH_R * cosf(lat)) / DEG;
  return Target{v.lat_e7 + static_cast<int32_t>(lroundf(dlat_deg * 1e7f)),
                v.lon_e7 + static_cast<int32_t>(lroundf(dlon_deg * 1e7f)),
                alt > MIN_ALT_M ? alt : MIN_ALT_M};
}

void Avoidance::start(Manoeuvre m, const Vehicle& v, uint32_t guided_mode, uint32_t now_ms) {
  manoeuvre = m;
  previous_mode = v.mode;
  guided_mode_ = guided_mode;
  started_ = last_threat_ = passes_ = now_ms;
  target = destination(m, v);
  in_guided_ = false;
}

End Avoidance::update(bool threat, float tau_s, uint32_t mode, uint32_t now_ms) {
  if (threat) {
    last_threat_ = now_ms;
    if (tau_s > 0) passes_ = now_ms + static_cast<uint32_t>(lroundf(tau_s * 1000.0f));
  }
  if (mode == guided_mode_) {
    in_guided_ = true;
  } else if (in_guided_) {
    return End::PILOT;  // it was in GUIDED and someone took it out
  }
  // the later of the two; signed differences stay right across millis() wrapping
  const uint32_t until =
      static_cast<int32_t>(passes_ - last_threat_) > 0 ? passes_ : last_threat_;
  if (static_cast<int32_t>(now_ms - until) >= static_cast<int32_t>(CLEAR_HOLD_MS)) {
    return End::CLEAR;
  }
  if (now_ms - started_ >= MAX_MS) return End::TIMEOUT;
  return End::GOING;
}

void Avoider::begin(Manoeuvre m, const Vehicle& v, uint32_t now_ms) {
  if (active_ || m == NONE) return;
  a_.start(m, v, PLANE_GUIDED, now_ms);
  active_ = starting_ = true;
  last_end_ = End::GOING;
  gave_up_ = false;
}

Send Avoider::want(uint16_t command, uint32_t now_ms) {
  pending_ = command;
  tries_ = 0;
  sent_ms_ = now_ms;
  return command == CMD_DO_REPOSITION ? Send::REPOSITION : Send::SET_MODE;
}

Send Avoider::loop(bool threat, float tau_s, const Vehicle& v, uint32_t now_ms) {
  if (starting_) {
    starting_ = false;
    a_.update(threat, tau_s, v.mode, now_ms);
    return want(CMD_DO_REPOSITION, now_ms);
  }
  if (active_) {
    const End end = a_.update(threat, tau_s, v.mode, now_ms);
    if (end != End::GOING) {
      active_ = false;
      last_end_ = end;
      if (end == End::PILOT) {
        pending_ = 0;  // the pilot has it: send nothing more
        return Send::NOTHING;
      }
      return want(CMD_DO_SET_MODE, now_ms);  // back to the previous mode
    }
  }
  if (pending_ != 0 && now_ms - sent_ms_ >= ACK_WAIT_MS) {
    if (++tries_ >= SENDS) {
      pending_ = 0;
      gave_up_ = true;
      return Send::NOTHING;
    }
    sent_ms_ = now_ms;
    return pending_ == CMD_DO_REPOSITION ? Send::REPOSITION : Send::SET_MODE;
  }
  return Send::NOTHING;
}

void Avoider::ack(uint16_t command, uint8_t result) {
  if (pending_ != 0 && command == pending_) {
    last_result_ = result;
    pending_ = 0;
  }
}

}  // namespace gozcu
