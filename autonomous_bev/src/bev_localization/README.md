# bev_localization

Planar EKF fuses metric odometry and IMU angular velocity.

See the [workspace guide](../../README.md) for setup and mode restrictions.

Launch `localization.launch.py` to load `config/ekf.yaml`. It fuses forward wheel velocity, planar visual velocity and IMU yaw rate. Supply measured covariances at the publishers; this package does not generate synthetic uncertainty or convert raw encoder ticks. The EKF owns `odom → base_link`.
