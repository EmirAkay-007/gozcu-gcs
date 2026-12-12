// The Arduino core calls latency_test.ino makes, for tests/test_latency_meter.py to compile it.
#pragma once
#include <stdint.h>
#include <stdlib.h>
#define HIGH 1
#define LOW 0
#define OUTPUT 1
inline void pinMode(int, int) {}
inline void digitalWrite(int, int) {}
inline long random(long lo, long hi) { return lo + rand() % (hi - lo); }
