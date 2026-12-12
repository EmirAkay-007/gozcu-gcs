// Just enough of Arduino_RouterBridge for tests/test_gozcu_link.py to build mcu/gozcu_link.h
// on the computer: millis() is a variable the test sets, and provide_safe() only records the
// names (the test calls the handlers itself, as the library would between two loop() passes).
#pragma once
#include <stdint.h>
#include <string>
#include <vector>

inline uint32_t fake_millis = 0;
inline uint32_t millis() { return fake_millis; }

struct StubBridge {
  std::vector<std::string> names;
  bool refuse = false;  // the router refuses the names
  void begin() {}
  template <typename F>
  bool provide_safe(const char* name, F&&) {
    names.emplace_back(name);
    return !refuse;
  }
};
inline StubBridge Bridge;
