# bev_bringup

Explicit mode selection. Full system is intentionally unavailable.

See the [workspace guide](../../README.md) for setup and mode restrictions.

`bev_bringup.launch.py` defaults to `description`. It can run the static `simulation` scene, four-camera `calibration`, EKF-only `localisation`, stereo `mapping`, or map-server-only `navigation`. It rejects `full_system`; no mode starts motor interfaces.

`mode:=ultrasonic` starts the Arduino bridge and strict diagnostic stop supervisor. Pass `sensor_config` and `ultrasonic_stop_config`; set `enable_ultrasonic_ml:=true` and provide `ultrasonic_model_config` for advisory inference. See the [ultrasonic guide](../../docs/ultrasonic.md).
