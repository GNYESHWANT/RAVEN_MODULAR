#include <cassert>
#include <iostream>
#include <vector>
#include "Arduino.h"

// Substitute fixture pin/timing settings, without modifying the checked-in
// firmware configuration. Compile the same acquisition state machine.
struct SensorConfig {
  uint8_t trigger, echo;
  uint16_t min_mm, max_mm;
  uint32_t echo_timeout_us, quiet_us;
};
constexpr SensorConfig sensors[8] = {
  {2,3,20,200,1600,200}, {4,5,20,200,1600,200}, {6,7,20,200,1600,200}, {8,9,20,200,1600,200},
  {10,11,20,200,1600,200}, {12,13,20,200,1600,200}, {14,15,20,200,1600,200}, {16,17,20,200,1600,200}};
constexpr bool configured = true;
constexpr uint32_t baud = 115200, speed_mm_per_second = 340000;
constexpr uint16_t trigger_us = 10;
#include "firmware_under_test.inc"

HostSerial Serial;
uint32_t simulated = 0;
std::vector<uint8_t> fired;
std::vector<uint32_t> times;
int active = -1;
uint32_t last_fall[8] = {};
uint32_t micros() { return simulated; }
void pinMode(uint8_t, uint8_t) {}
void digitalWrite(uint8_t pin, uint8_t value) {
  if (value == HIGH) {
    assert(active < 0);
    active = pin;
    fired.push_back(pin);
    times.push_back(simulated);
  } else if (active == pin) {
    last_fall[(pin-2)/2] = simulated;
    active = -1;
  }
}
int digitalRead(uint8_t pin) {
  auto i = (pin-3)/2;
  if (!last_fall[i] || i == 1) return LOW;  // timeout
  uint32_t age = simulated - last_fall[i];
  return age >= 100 && age < (i == 2 ? 150 : 700);  // slot 2 too short
}
int main() {
  setup();
  while (Serial.output.find('\n') == std::string::npos && simulated < 100000) { loop(); simulated += 5; }
  assert(fired.size() == 8);
  for (size_t i=0; i<8; ++i) {
    assert(fired[i] == 2 + 2*i);
    if (i) assert(times[i] - times[i-1] >= 1810);
  }
  std::cout << Serial.output;
}
