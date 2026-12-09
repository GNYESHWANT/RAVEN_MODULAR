#include "sensor_config.h"
#include <stdio.h>

// Polled, active-high trigger/echo reference driver. Do not use with other
// electrical interfaces without an adapter. No delay() or pulseIn().
enum Phase { IDLE, TRIGGER, WAIT_RISE, WAIT_FALL, QUIET, SEND };
Phase phase = IDLE;
uint8_t slot = 0, mask = 0;
uint32_t phase_start = 0, trigger_end = 0, rise = 0, sequence = 0, sweep_start = 0;
uint16_t distances[8] = {};
char payload[200], line[220];
size_t sent = 0, length = 0;
bool ready = false;

uint32_t crc32(const char *text) {
  uint32_t crc = 0xffffffffUL;
  for (; *text; ++text) {
    crc ^= static_cast<uint8_t>(*text);
    for (int b = 0; b < 8; ++b) crc = (crc >> 1) ^ ((crc & 1) ? 0xedb88320UL : 0);
  }
  return ~crc;
}

void setup() {
  if (!configured || !trigger_us || !speed_mm_per_second || !baud) return;
  for (uint8_t i = 0; i < 8; ++i) {
    const auto &s = sensors[i];
    if (s.trigger == s.echo || !s.min_mm || s.min_mm >= s.max_mm || !s.quiet_us ||
        uint64_t(s.echo_timeout_us) + s.quiet_us >= 0x80000000ULL ||
        s.echo_timeout_us < (2000000ULL * s.max_mm + speed_mm_per_second - 1) / speed_mm_per_second) return;
    for (uint8_t j = 0; j < i; ++j) {
      if (s.trigger == sensors[j].trigger || s.trigger == sensors[j].echo ||
          s.echo == sensors[j].trigger || s.echo == sensors[j].echo) return;
    }
  }
  Serial.begin(baud);
  for (const auto &s : sensors) {
    digitalWrite(s.trigger, LOW);
    pinMode(s.trigger, OUTPUT);
    pinMode(s.echo, INPUT);
  }
  ready = true;
}

void finish(uint32_t now, uint32_t duration) {
  const auto &s = sensors[slot];
  const uint64_t mm = uint64_t(duration) * speed_mm_per_second / 2000000ULL;
  // Reject impossible/out-of-range samples; do not average away a close echo.
  distances[slot] = 0;
  if (mm >= s.min_mm && mm <= s.max_mm) {
    distances[slot] = uint16_t(mm);
    mask |= uint8_t(1U << slot);
  }
  phase_start = now;
  phase = QUIET;
}

void emit() {
  const uint32_t completed = micros();
  const int n = snprintf(payload, sizeof(payload),
    "{\"version\":1,\"sequence\":%lu,\"timestamp_us\":%lu,\"sweep_us\":%lu,\"distance_mm\":[%u,%u,%u,%u,%u,%u,%u,%u],\"valid_mask\":%u}",
    (unsigned long)sequence++, (unsigned long)completed, (unsigned long)(completed - sweep_start),
    unsigned(distances[0]), unsigned(distances[1]), unsigned(distances[2]), unsigned(distances[3]),
    unsigned(distances[4]), unsigned(distances[5]), unsigned(distances[6]), unsigned(distances[7]), unsigned(mask));
  if (n <= 0 || size_t(n) >= sizeof(payload)) { phase = IDLE; return; }
  const int m = snprintf(line, sizeof(line), "%08lx %s\n", (unsigned long)crc32(payload), payload);
  if (m <= 0 || size_t(m) >= sizeof(line)) { phase = IDLE; return; }
  sent = 0;
  length = size_t(m);
  phase = SEND;
}

void loop() {
  if (!ready) return;
  uint32_t now = micros();
  const auto &s = sensors[slot];
  switch (phase) {
    case IDLE:
      if (slot == 0) { mask = 0; sweep_start = now; }
      if (digitalRead(s.echo)) { finish(now, 0); break; }
      digitalWrite(s.trigger, HIGH); phase_start = now; phase = TRIGGER; break;
    case TRIGGER:
      if (now - phase_start >= trigger_us) {
        digitalWrite(s.trigger, LOW); trigger_end = micros(); phase = WAIT_RISE;
      }
      break;
    case WAIT_RISE:
      if (now - trigger_end >= s.echo_timeout_us) finish(now, 0);
      else if (digitalRead(s.echo)) { rise = now; phase = WAIT_FALL; }
      break;
    case WAIT_FALL:
      if (now - trigger_end >= s.echo_timeout_us) finish(now, 0);
      else if (!digitalRead(s.echo)) finish(now, now - rise);
      break;
    case QUIET:
      if (now - phase_start >= s.quiet_us && now - trigger_end >= s.echo_timeout_us + s.quiet_us) {
        if (++slot == 8) { slot = 0; emit(); }
        else phase = IDLE;
      }
      break;
    case SEND: {
      int room = Serial.availableForWrite();
      if (room > 0) {
        size_t count = length - sent;
        if (count > size_t(room)) count = size_t(room);
        sent += Serial.write(reinterpret_cast<const uint8_t *>(line + sent), count);
      }
      if (sent == length) phase = IDLE;
      break;
    }
  }
}
