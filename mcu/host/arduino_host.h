// The Arduino calls example.ino uses, on a Linux computer: Serial1 is a TCP connection to
// an autopilot (SITL's port 5763, where the MCU would be), digitalWrite prints the LEDs.
// For host/sitl_run.cpp only.
#pragma once
#include <arpa/inet.h>
#include <fcntl.h>
#include <math.h>
#include <netinet/in.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

#define HIGH 1
#define LOW 0
#define OUTPUT 1

struct HostSerial {
  int fd = -1;
  int peeked = -1;
  bool connect_to(const char* ip, int port) {
    fd = socket(AF_INET, SOCK_STREAM, 0);
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_port = htons(static_cast<uint16_t>(port));
    inet_pton(AF_INET, ip, &a.sin_addr);
    if (connect(fd, reinterpret_cast<sockaddr*>(&a), sizeof a) != 0) return false;
    fcntl(fd, F_SETFL, O_NONBLOCK);
    return true;
  }
  void begin(unsigned long) {}
  int available() {
    if (peeked < 0) {
      uint8_t c;
      if (recv(fd, &c, 1, 0) == 1) peeked = c;
    }
    return peeked >= 0 ? 1 : 0;
  }
  int read() {
    if (!available()) return -1;
    const int c = peeked;
    peeked = -1;
    return c;
  }
  size_t write(const uint8_t* b, size_t n) { return static_cast<size_t>(send(fd, b, n, 0)); }
};
inline HostSerial Serial1;  // one for every file that includes this

static inline uint32_t millis() {
  timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return static_cast<uint32_t>(ts.tv_sec * 1000 + ts.tv_nsec / 1000000);
}
static inline void pinMode(int, int) {}
void host_led(int pin, int value);  // in sitl_run.cpp
static inline void digitalWrite(int pin, int value) { host_led(pin, value); }
