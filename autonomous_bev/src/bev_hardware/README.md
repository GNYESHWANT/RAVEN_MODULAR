# bev_hardware

Locked hardware boundary. No transport or robot actuation is implemented.

See the [workspace guide](../../README.md) for setup and mode restrictions.

`src/locked_system.cpp` registers `bev_hardware/LockedSystem`, a C++ `ros2_control` plugin that returns an error on initialization and exposes no command handles. No launch references it. Measurements belong in `config/mechanical_parameters.yaml`; null means unknown. See the [hardware checklist](../../docs/hardware_checklist.md).
