# Autonomous BEV development workspace

A **non-actuating ROS 2 Humble prototype** for a 3.221 m × 1.571 m low-speed BEV. The wheelbase is 2.361 m; the reported 1.406 m separation needs reference-point verification. The 167/80 R14 tyre's 0.3114 m theoretical radius is not an encoder scale. The target has four USB cameras, eight ultrasound sensors, an IMU, and eight actuators (two drive, two linked steering, four suspension). No steering topology, wheel arrangement, motor protocol, depth or mass is inferred.

```mermaid
flowchart LR
  USB[Four USB cameras] --> Capture[bev_camera]
  Capture --> Segment[bev_perception: class mask]
  Stereo[Optional calibrated stereo] --> VO[RTAB-Map stereo odometry]
  VO --> EKF[bev_localization]
  IMU[External IMU and metric wheel odometry] --> EKF
  Stereo --> SLAM[RTAB-Map mapping]
  EKF --> SLAM
  Map[Existing occupancy map] --> Server[Nav2 map server]
  Range[Eight external Range streams] --> Stop[Diagnostic stop latch]
  Planner[Future validated planner and control] -. blocked .-> Hardware[Unconfigured hardware]
```

## Setup

On Ubuntu 22.04 install ROS 2 Humble, `ros-dev-tools`, and optionally Gazebo Classic for the static scene. Initialise rosdep (`sudo rosdep init` once and `rosdep update`), then run from this directory:

```bash
./install.sh
source install/setup.bash
ros2 launch bev_bringup bev_bringup.launch.py
```

RViz fixed frame: `base_footprint`; add RobotModel using `/robot_description`. The model is an envelope; frame translations and body height are preview placeholders. Do not use these transforms in calibrated mapping. Gazebo Classic must be on PATH for `mode:=simulation`; this scene is stationary and not a dynamics/navigation simulation.

For Python use the same interpreter ABI as ROS when running perception and make locally installed ROS bindings available to your environment. Use a virtualenv with `--system-site-packages` on Humble and do not install conflicting OpenCV distributions in the same environment.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

FastAPI serves `/status` and `/docs`. It has no ROS or hardware command path; status describes build capabilities, not telemetry.

## Where each module lives

| Layer | Module |
|---|---|
| Chassis and TF preview | [bev_description](src/bev_description) |
| Measurement manifest and driver boundary | [bev_hardware](src/bev_hardware) |
| USB acquisition | [bev_camera](src/bev_camera) |
| External sensor contract | [bev_sensors](src/bev_sensors) |
| Road inference | [bev_perception](src/bev_perception) and [road ML](ml/road_segmentation) |
| Metric state estimation | [bev_localization](src/bev_localization) |
| Optional stereo mapping | [bev_slam](src/bev_slam) |
| Static map loading | [bev_navigation](src/bev_navigation) |
| Command boundary | [bev_vehicle_control](src/bev_vehicle_control) |
| Diagnostic stop latch | [bev_safety](src/bev_safety) |
| Launch modes | [bev_bringup](src/bev_bringup) |

## Launch and integration

`mode:=calibration` requires `front_device`, `rear_device`, `left_device`, `right_device` arguments; use `/dev/v4l/by-id/...`. Check video permissions, USB bandwidth and publisher rate if frames drop. The node stamps frames after reading, not at hardware exposure; **not suitable for stereo synchronisation**. Calibrate intrinsics offline using the [calibration guide](ml/camera_calibration); measure optical-frame extrinsics separately. For road inference launch `ros2 launch bev_perception perception.launch.py model:=/absolute/model.pt` using a trusted export.

`mode:=localisation` starts the EKF. Feed metric `nav_msgs/Odometry` and `sensor_msgs/Imu` with measured covariance and calibrated TF. See [topic and TF notes](docs/interfaces.md). The EKF owns `odom → base_link` only; no other producer may publish that transform.

To try stereo mapping, provide a calibrated, hardware-synchronised rectified pair, its matching optical frames/CameraInfo and a writable database. Start the EKF separately, then launch `bev_slam visual_slam.launch.py` with `left_image`, `right_image`, `left_info`, `right_info` and `database` arguments. RTAB-Map owns `map → odom`. Verify `/map` is an `OccupancyGrid`, then save it with `ros2 run nav2_map_server map_saver_cli -f /absolute/path/community --ros-args -p map_subscribe_transient_local:=false` for a volatile publisher (otherwise use the default transient-local subscription). Four independent USB cameras do not satisfy this mapping contract. Monocular feature tracking and saved-database relocalisation are not implemented.

`mode:=navigation` is **map display and diagnostics only**. Pass `map:=/absolute/map.yaml` from a survey or the synthetic fixture in `src/bev_navigation/maps/`. No Nav2 controller, recoveries, pose localisation or motion outputs are started. In RViz select frame `map` and add Map. `full_system` is rejected.

## Validation and next stages

```mermaid
flowchart LR
  A[Envelope and contracts] --> B[Offline ML and static world]
  B --> C[Validate calibrated sensors and metric mapping]
  C --> D[Measure linkage and develop dynamics simulation]
  D --> E[Verify planning and fault handling in simulation]
  E --> F[Independent safety review before bench integration]
```

See the [hardware gate checklist](docs/hardware_checklist.md). The C++ `ros2_control` plugin is a lockout stub that rejects initialization; a real driver, physical kinematics, dynamic simulation and closed-loop navigation are not implemented. No site data or pretrained checkpoint is bundled. Software monitoring does not provide an independent e-stop, and must never be the only protective system. ROS build/launch, RViz, Gazebo and hardware tests require a provisioned host and have not been run here. The synthetic ML test checks executable tensor/data/export plumbing, not field accuracy.

## Arduino ultrasonic and narrow-passage perception

Use the [ultrasonic operating guide](docs/ultrasonic.md) for Arduino wiring, protocol, mounting, launch and safety; the [ML workspace](ml/ultrasonic_ml/README.md) documents collection, modelling and evaluation. `mode:=ultrasonic` explicitly starts the serial bridge and independent diagnostic supervisor, with ML opt-in. No mode permits motor commands, and no sonar inference authorizes traversal.
