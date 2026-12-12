// The latency test's arithmetic, with no Arduino in it so that tests/test_latency_meter.py can
// check it on the computer. latency_test.ino drives it.
//
// The MCU switches an LED in front of the camera and notes when (toggled()). The MPU reports
// the brightness of the LED's patch of the picture with every frame it has processed
// (level()). The first report that crosses halfway between the LED's off and on brightness,
// towards the new state, closes one measurement: camera exposure, the Wi-Fi stream, decoding,
// the frame's processing and the Bridge, all on the MCU's own clock.
//
// The off and on brightness are learnt, not set: the level reports between SETTLE_MS after a
// switch and the next switch are averaged per state. Measuring starts once both are known and
// at least MIN_CONTRAST apart (otherwise the camera does not see the LED: wrong patch, too dim).
#pragma once

#include <stdint.h>

namespace latency {

constexpr uint32_t SETTLE_MS = 600;   // a switch has surely been seen after this long
constexpr uint32_t TIMEOUT_MS = 700;  // not seen by then: counted as missed
constexpr int MIN_CONTRAST = 20;      // of 255
constexpr int MAX_SAMPLES = 100;

class Meter {
 public:
  // The LED was switched (on: lit) at now_ms.
  void toggled(bool on, uint32_t now_ms) {
    if (waiting_) missed_++;  // the previous one was never seen
    on_ = on;
    switched_ms_ = now_ms;
    waiting_ = ready();
  }

  // The MPU reports the patch's brightness (0-255) at now_ms.
  void level(int value, uint32_t now_ms) {
    const uint32_t since = now_ms - switched_ms_;
    if (waiting_) {
      const int mid = (sum_on_ / n_on_ + sum_off_ / n_off_) / 2;
      if (on_ ? value > mid : value < mid) {
        if (count_ < MAX_SAMPLES) samples_[count_++] = static_cast<uint16_t>(since);
        waiting_ = false;
      } else if (since > TIMEOUT_MS) {
        missed_++;
        waiting_ = false;
      }
      return;
    }
    if (since >= SETTLE_MS) {  // the LED is surely seen as it is: learn its brightness
      if (on_) {
        sum_on_ += value;
        n_on_++;
      } else {
        sum_off_ += value;
        n_off_++;
      }
    }
  }

  bool ready() const {
    if (n_on_ == 0 || n_off_ == 0) return false;
    const int d = sum_on_ / n_on_ - sum_off_ / n_off_;
    return d >= MIN_CONTRAST;
  }
  bool done() const { return count_ >= MAX_SAMPLES; }
  int count() const { return count_; }
  int missed() const { return missed_; }
  int level_on() const { return n_on_ ? static_cast<int>(sum_on_ / n_on_) : -1; }
  int level_off() const { return n_off_ ? static_cast<int>(sum_off_ / n_off_) : -1; }

  // The p-th percentile (0-100) of the latencies so far, ms; nearest rank on a sorted copy.
  uint16_t percentile(int p) const {
    if (count_ == 0) return 0;
    uint16_t s[MAX_SAMPLES];
    for (int i = 0; i < count_; i++) {  // insertion sort: at most 100 numbers
      uint16_t v = samples_[i];
      int j = i;
      while (j > 0 && s[j - 1] > v) {
        s[j] = s[j - 1];
        j--;
      }
      s[j] = v;
    }
    int rank = (p * count_ + 99) / 100;  // ceil(p/100 * n), 1-based
    if (rank < 1) rank = 1;
    return s[rank - 1];
  }

 private:
  bool on_ = false, waiting_ = false;
  uint32_t switched_ms_ = 0;
  int32_t sum_on_ = 0, sum_off_ = 0;
  int32_t n_on_ = 0, n_off_ = 0;
  uint16_t samples_[MAX_SAMPLES] = {};
  int count_ = 0, missed_ = 0;
};

// The safe-mode test: how long after the last message a watchdog fires. The MCU cannot know
// when the MPU froze, only when it last heard it; so this is an upper bound of the reaction.
class WatchdogTimer {
 public:
  // Every loop: alive now? last_ms: when the watched message last came.
  // Returns the time from last_ms to the moment it was found missing (> 0), once, else 0.
  uint32_t check(bool alive, uint32_t last_ms, uint32_t now_ms) {
    uint32_t out = 0;
    if (was_alive_ && !alive) out = now_ms - last_ms;
    was_alive_ = alive;
    return out;
  }

 private:
  bool was_alive_ = false;
};

}  // namespace latency
