# bev_description

Measured envelope and provisional sensor frames; no physical actuator geometry.

See the [workspace guide](../../README.md) for setup and mode restrictions.

`robot_description.launch.py` expands `urdf/bev.urdf.xacro` and starts RViz and robot state publisher. Add RobotModel and select `base_footprint`. Sensor names are stable, but the model omits unverified wheel, suspension and steering geometry and has no dynamics parameters.
