# bev_safety

Latched, diagnostic-only ultrasonic stop supervisor; never a substitute for a hardwired stop.

See the [workspace guide](../../README.md) for setup and mode restrictions.

Run `ros2 launch bev_safety safety.launch.py` with an isolated ROS graph. The node initially asserts stop until all eight streams have valid samples. An out-of-range, near or missing/stale sample latches stop; there is no reset service. The monotonic-clock watchdog only measures receipt timing, not measurement age or stuck-at values. Restarting a process is not a validated safety reset. Defaults are diagnostic test values, not measured stopping distances.

Ultrasonic bringup sets `require_measured_stop_profile` and requires real braking/latency inputs rather than accepting the legacy diagnostic threshold. It also rejects stale or unset host stamps. See [operating limitations and calibration](../../docs/ultrasonic.md).
