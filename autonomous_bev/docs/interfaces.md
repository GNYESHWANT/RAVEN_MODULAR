# ROS interfaces

| Topic | Type and units | Frame / timing |
|---|---|---|
| `/camera/{front,rear,left,right}/image_raw` | `sensor_msgs/Image`, BGR8 | `camera_{side}` preview frame; nominal 15 Hz, read completion stamp |
| `/perception/road_classes` | `sensor_msgs/Image`, mono8 class IDs | input header; inference-limited rate, not range |
| `/ultrasonic/{front_left,front_center,front_right,rear_left,rear_center,rear_right,left,right}` | `sensor_msgs/Range`, metres | calibrated sensor frame; continuously faster than watchdog timeout |
| `/imu/data` | `sensor_msgs/Imu`, rad/s and m/s² | `imu_link`, source timestamps and measured covariance |
| `/odom/wheel`, `/odom/visual` | `nav_msgs/Odometry`, metres, m/s, rad/s | pose in `odom`, twist in `base_link` or correctly transformable child; metric sources only |
| `/odometry/filtered` | `nav_msgs/Odometry` | planar EKF, nominal 30 Hz |
| `/vehicle/emergency_stop` | `std_msgs/Bool`, true inhibits | diagnostic heartbeat at 20 Hz, transient local; absence must not be interpreted as permission |
| `/map` | `nav_msgs/OccupancyGrid` | map frame; run either map server or SLAM publisher for this topic |

TF ownership: description owns static body/sensor mounts in preview only; EKF owns `odom → base_link`; RTAB-Map owns `map → odom` in stereo mapping. When integrating calibrated sensors, replace preview geometry rather than running competing static publishers. No `/cmd_vel` subscriber forwards to hardware. There are no drive, steering or suspension command topics in this profile.

The optional [ultrasonic stack](ultrasonic.md) adds the aggregate, diagnostics, perception and finite observation topics. Only one sensor adapter should publish the eight original Range streams.
