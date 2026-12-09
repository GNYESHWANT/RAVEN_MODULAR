#pragma once
#include <Arduino.h>

struct SensorConfig {
  uint8_t trigger, echo;
  uint16_t min_mm, max_mm;
  uint32_t echo_timeout_us, quiet_us;
};
// Wire order: FL, FC, FR, RL, RC, RR, L, R. Fill every slot from actual datasheets.
constexpr SensorConfig sensors[8] = {};
constexpr bool configured = false;
constexpr uint32_t baud = 115200;
constexpr uint16_t trigger_us = 0;  // TODO verified active-high pulse duration
constexpr uint32_t speed_mm_per_second = 0;  // TODO calibrated environmental assumption
