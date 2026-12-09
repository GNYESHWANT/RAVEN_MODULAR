# bev_navigation_ultrasonic

Provides a disabled Nav2 Humble `RangeSensorLayer` overlay. On a calibrated simulation or instrumented test stack, merge `sonar_layer` into the local costmap's existing `plugins` list, configure `no_readings_timeout`, and enable the layer only after reviewing sensor TF and costmap behavior. The bridge supplies eight native finite `Range` observations on `/ultrasonic/observations/*`. It does not fabricate scan rays, point returns or free space for no echoes.

A Range layer is probabilistic; `clear_on_max_reading: false` only prevents special clearing on max-range returns, not free-space updates inside the layer's beam model. Validate this behavior before use. Do not propagate local ultrasound into a global traversability guarantee or make Collision Monitor rely on ML. The existing Nav2 launch is map-server-only, so this package does not start a costmap, Collision Monitor or controller. There is no `/cmd_vel` passthrough.
