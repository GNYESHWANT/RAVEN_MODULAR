# bev_slam

RTAB-Map stereo entry point. Requires an externally calibrated rectified stereo pair.

See the [workspace guide](../../README.md) for setup and mode restrictions.

`visual_slam.launch.py` launches `rtabmap_odom/stereo_odometry` and `rtabmap_slam/rtabmap`. Supply rectified image and CameraInfo topics, exact timestamps, calibrated TF and a database filename. Stereo publishes metric `/odom/visual` with TF off. Mapping consumes `/odometry/filtered` and owns `map → odom`. No fallback produces depth from the four USB cameras.
