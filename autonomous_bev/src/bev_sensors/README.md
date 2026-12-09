# bev_sensors

External adapters must publish IMU and eight Range topics. No device protocol is assumed.

See the [workspace guide](../../README.md) for setup and mode restrictions.

External device adapters must publish all eight `sensor_msgs/Range` topics plus `sensor_msgs/Imu` per the [interface contract](../../docs/interfaces.md). Confirm frame orientation, units, timestamps, range validity, update frequency and IMU covariance with recorded bag data. No fake range or IMU data is emitted.
