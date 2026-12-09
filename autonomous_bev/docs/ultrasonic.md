# Eight-sensor ultrasonic integration

```mermaid
flowchart LR
  A[Arduino sequential echo sweeps] -->|CRC32 + JSON over USB| B[bev_ultrasonic bridge]
  B --> R[Eight sensor_msgs/Range topics]
  B --> S[UltrasonicArray]
  B --> D[Serial diagnostics]
  B -->|Valid finite returns only| C[Optional Nav2 RangeSensorLayer]
```

## Sensor order, mounting and electrical setup

Wire slots are logical labels, **not mounting coordinates**. Use the [firmware instructions](../firmware/arduino_ultrasonic/README.md) for the trigger/echo electrical contract and fill the [mount template](../config/ultrasonic/sensor_positions.yaml) from measurements. Publish calibrated sensor TF with sensor +X along the acoustic axis and match each `Range.header.frame_id`; do not run the provisional preview transforms for these frames on the same graph. Validate TF, acoustics, field of view, interference and end-to-end timing. No numeric mounting guesses are supplied.

```mermaid
flowchart TB
  F[Front: front_left · front_center · front_right]
  F --- X[Body frame: +X forward · +Y left]
  L[left] --- X --- R[right]
  X --- B[Rear: rear_left · rear_center · rear_right]
```

**Exact slot order 0–7:** `front_left`, `front_center`, `front_right`, `rear_left`, `rear_center`, `rear_right`, `left`, `right`. Invalid measurements do not imply a distant obstacle or free space.

## Wire format and clocks

UART/USB serial is 8N1 at matching configured baud. One ASCII line is `8 hex digits + ASCII space + compact JSON + LF`. CRC is IEEE CRC-32 (`zlib.crc32`) over the exact JSON bytes, excluding the prefix and newline. A CRC detects accidental corruption, not hostile injection. Payload example (without prefix):

```json
{"version":1,"sequence":125,"timestamp_us":12345678,"sweep_us":45678,"distance_mm":[450,380,520,610,300,410,550,490],"valid_mask":255}
```

`sequence` and completion `timestamp_us` are uint32 and wrap; `sweep_us` is elapsed acquisition time for the whole sweep. Bit `i` set indicates slot `i` is valid. Invalid slots are exactly zero; nonzero integers are mm and must fit uint16. Host rejects malformed, oversized, CRC-invalid, duplicate, backwards and delayed multi-frame reads. A sequence gap is counted and the first post-gap sweep dropped. Corruption never refreshes receipt health. Disconnect retries on I/O failure; reconnect resets sequence state. Repeated backward sequences after MCU reset require reopening the port. Source clock is not synchronized: ROS stamps are **host receipt**, not common-exposure stamps. USB/DDS delays and single-frame backlog cannot be diagnosed from receipt stamps alone; measure the worst case and include it in your independent watchdog/stop design.

## ROS operation

Install dependencies and build as in the [workspace guide](../README.md). Copy `src/bev_ultrasonic/config/sensors.yaml` and `src/bev_bringup/config/ultrasonic_stop.yaml` to local configuration files first. Board timing, host config, model ID and TF must describe the same installation. From a sourced overlay:

```bash
ros2 launch bev_bringup bev_bringup.launch.py mode:=ultrasonic \
  sensor_config:=/absolute/sensors.yaml ultrasonic_stop_config:=/absolute/stop.yaml
```

To add inference, pass `enable_ultrasonic_ml:=true ultrasonic_model_config:=/absolute/model.yaml` after configuring a trusted artifact, the same installation ID and optional mount file in a copy of `ml/ultrasonic_ml/config/model_config.yaml`. The bringup does not start motors, planner, mapping or a second safety supervisor. Do not run it alongside another `/vehicle/emergency_stop` publisher.

| Topic | Contents |
|---|---|
| `/ultrasonic/<slot>` | `sensor_msgs/Range` m, radians, ultrasound; invalid is NaN; best effort |
| `/ultrasonic/observations/<slot>` | Subset: valid finite Range strictly below max; best effort |
| `/ultrasonic/array` | `bev_ultrasonic_msgs/UltrasonicArray`; mm, validity, status, clocks and ID; best effort |
| `/ultrasonic/status` | `diagnostic_msgs/DiagnosticArray`; corruption, sequence gaps and receipt health |
| `/bev/perception/ultrasonic_class`, `/bev/perception/ultrasonic_confidence` | advisory `String`, `Float32` (0–1, zero on abstention) |
| `/bev/perception/ultrasonic_status` | diagnostics, raw vote, geometry status, model data origin |

```mermaid
flowchart LR
  R[Array: 8 distances and 8 flags] --> V[Schema, time, ID and validity checks]
  V --> M[16 features to classifier]
  V --> G[Measured left and right lateral cones]
  M --> C[Confidence plus repeat agreement]
  C --> O[Advisory label]
  G --> O
  O --> X[No swept-path authorization]
```

```mermaid
flowchart LR
  D[Measured sessions and manual labels] --> S[Split by physical setup]
  S --> T[Forest, tree, extra trees]
  T --> V[Rank on validation, assess winner on held-out test]
  V --> A[Versioned trusted artifact]
  A --> I[Desktop ROS inference]
```

```mermaid
flowchart LR
  T[Measured side mounts and field of view] --> B[Bounds on lateral return projections]
  R[Side echo distances] --> B
  B --> M[Compare to half of 1.571 m plus side margin]
  M --> N[Local low-clearance or inconclusive / local-only observation]
```

Side returns can flag limited local margins but do not reconstruct walls or validate turns, blind zones or a swept path. Unmeasured geometry stays provisional. Classification is not clearance evidence. See the [Nav2 overlay guide](../src/bev_navigation_ultrasonic/README.md) for optional local map integration. Global mapping and Collision Monitor are not changed.

```mermaid
flowchart LR
  R[Raw Range] --> W[Independent stale and distance checks]
  P[Measured braking and latency profile] --> W
  W --> S[Diagnostic stop latch]
  H[Independent hardwired stop] --> I[Future drive inhibit circuit]
  S -. future fail-closed command arbitration .-> I
  M[ML observations] --> A[Advisory only]
```

Strict ultrasonic bringup holds stop until there is a measured profile and all sensors are healthy. The threshold is `maximum_speed × maximum_latency + maximum_speed² / (2 × minimum_deceleration) + margin`. Include worst-case sweep/transport/processing/watchdog/brake latency, grade, load and surface. Do not treat the placeholder timeout as safe or use the formula without validating assumptions and measured stopping trials. Too-short sensor range, invalid measurements, or stale streams cause stop independently of ML. The existing latch has no reset service. The repository still has **no drive authority or command arbiter**; `/vehicle/emergency_stop` is a diagnostic signal, not a certified or hardware stop. A future arbiter must treat heartbeat loss as stop, arbitrate conflicting commands and be validated independently with the physical circuit.

## Verification

`python -m unittest discover -s tests -v` exercises serial framing, sequence rollover, stop policy, synthetic model training/validation/artifact gating, geometry and a C++ host firmware round trip. On Humble, additionally run `colcon build`, `ros2 topic hz /ultrasonic/array`, inspect individual Range frames and `ros2 topic echo /ultrasonic/status`, unplug USB and obstruct one sensor at a time while disabled. Verify diagnostic stale response and latched stop; independently validate the hardwired circuit. Board compilation, physical echo tests, runtime ROS integration and Nav2 simulation have not been validated in the sandbox.
