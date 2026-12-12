// What sketch.ino takes from Arduino_RouterBridge, on the computer, for host/sketch_run.cpp:
// the Bridge only registers the names (sketch_run.cpp calls gozcu_link's handlers itself,
// as the router would between two passes of loop()), Monitor prints to stdout.
#pragma once
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define INPUT_PULLUP 2

int host_switch(int pin);  // in sketch_run.cpp: LOW = ARM
static inline int digitalRead(int pin) { return host_switch(pin); }

struct HostBridge {
  bool started = false;
  explicit operator bool() const { return started; }
  void begin() { started = true; }
  template <typename F>
  bool provide_safe(const char*, F&&) { return true; }
};
inline HostBridge Bridge;

void host_monitor(const char* text, bool end_line);  // in sketch_run.cpp
struct HostMonitor {
  void begin(unsigned long) {}
  void print(const char* s) { host_monitor(s, false); }
  void print(int v) { print(static_cast<long>(v)); }
  void print(long v) {
    char b[24];
    snprintf(b, sizeof b, "%ld", v);
    host_monitor(b, false);
  }
  void print(float v) {
    char b[24];
    snprintf(b, sizeof b, "%.2f", static_cast<double>(v));
    host_monitor(b, false);
  }
  template <typename T>
  void println(T v) {
    print(v);
    host_monitor("", true);
  }
};
inline HostMonitor Monitor;
