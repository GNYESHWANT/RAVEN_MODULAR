# bev_navigation

Offline map server; autonomous planning is blocked pending verified kinematics and localisation.

See the [workspace guide](../../README.md) for setup and mode restrictions.

Run `ros2 launch bev_navigation navigation.launch.py map:=/absolute/path/to/community.yaml`. The sample under `maps/` is synthetic. Only the map server is lifecycle-managed. Use RViz fixed frame `map`; no pose is estimated and no `/cmd_vel` is published.
