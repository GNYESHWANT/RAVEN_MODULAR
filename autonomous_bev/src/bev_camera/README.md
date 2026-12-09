# bev_camera

Four configurable V4L2 streams; use persistent device paths on the vehicle.

See the [workspace guide](../../README.md) for setup and mode restrictions.

`camera.launch.py` requires four `*_device` paths and publishes `/camera/<side>/image_raw`. Capture is unsynchronised and acquisition stamps reflect read completion. No lens rectification or CameraInfo publishing is wired in yet; see the [offline calibration tool](../../ml/camera_calibration).
