// Just enough of the Arduino API for tests/test_avoid_cpp.py to compile mcu/example.ino
// on the computer.
#pragma once
#include <math.h>
#include <stdint.h>
#include <stddef.h>
#define HIGH 1
#define LOW 0
#define OUTPUT 1
struct StubSerial {
  void begin(unsigned long) {}
  int available() { return 0; }
  int read() { return -1; }
  size_t write(const uint8_t*, size_t n) { return n; }
};
static StubSerial Serial1;
static inline uint32_t millis() { return 0; }
static inline void pinMode(int, int) {}
static inline void digitalWrite(int, int) {}
