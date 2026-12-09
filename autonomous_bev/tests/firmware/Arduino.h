#pragma once
#include <cstddef>
#include <cstdint>
#include <string>
constexpr uint8_t HIGH=1, LOW=0, INPUT=0, OUTPUT=1;
uint32_t micros();
void pinMode(uint8_t, uint8_t);
void digitalWrite(uint8_t, uint8_t);
int digitalRead(uint8_t);
struct HostSerial {
  std::string output;
  void begin(uint32_t) {}
  int availableForWrite() { return 13; }
  size_t write(const uint8_t *p, size_t n) { output.append(reinterpret_cast<const char *>(p), n); return n; }
};
extern HostSerial Serial;
