# bev_bringup

Explicit mode selection. Full system is intentionally unavailable.

See the [workspace guide](../../README.md) for setup and mode restrictions.

`bev_bringup.launch.py` defaults to `description`. It can run the static `simulation` scene, four-camera `calibration`, EKF-only `localisation`, stereo `mapping`, or map-server-only `navigation`. It rejects `full_system`; no mode starts motor interfaces.
