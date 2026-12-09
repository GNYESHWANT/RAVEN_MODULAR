# Arduino ultrasonic acquisition

The sketch supports separate active-high pulse trigger and echo lines, not an arbitrary sensor bus. It ships inert (`configured = false`). Select an actual Arduino-compatible board/FQBN and find each sensor's rated supply, logic levels, pulse timings, minimum retrigger interval, range and echo behavior. Never connect a 5 V echo directly to a non-tolerant GPIO. Confirm a common ground and regulator capacity; use appropriate level shifting and decoupling. Do not wire motors to this board as part of this integration.

```mermaid
flowchart LR
  PC[ROS computer] <-->|USB serial| A[Arduino]
  A -->|One configured trigger GPIO per slot| U[Eight modules]
  U -->|Level-compatible echo GPIO per slot| A
  P[Rated regulated supply and common ground] --- A
  P --- U
```

1. Fill `sensor_config.h`: pin pairs, pulse duration, calibrated sound speed, min/max range, echo timeout and additional quiet interval. Avoid reserved pins, including serial pins where applicable. `echo_timeout_us` must include the maximum round-trip time and sensor response latency. `quiet_us` adds time after the full echo window and after any early finish. Set both according to datasheets and then measure cross-talk with all mounts installed. Timeout or range-invalid echoes are rejected, not filled or averaged. Polling requires verified minimum detectable echo duration on your board; switch to timer input capture if needed.
2. Set `configured = true` only after electrical and timing review. Compile/upload from the workspace: `arduino-cli compile --fqbn <vendor:arch:board> firmware/arduino_ultrasonic` and `arduino-cli upload --fqbn <vendor:arch:board> -p <port> firmware/arduino_ultrasonic`. Compiler APIs require `Serial.availableForWrite()`; test your USB serial core's behavior.
3. Measure sweep and delivery timing under load. The loop sends in bounded chunks while no sensors are firing. An MCU reset restarts sequence at zero. Restart or physically reconnect the bridge after a reset if it reports backward sequence. Firmware timestamps wrap every ~71.6 minutes.

See the [protocol and operating guide](../../docs/ultrasonic.md). The host C++ harness exercises simulated GPIO echo timing but does not compile against a specific board or validate acoustic cross-talk.
