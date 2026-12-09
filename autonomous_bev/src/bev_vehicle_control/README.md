# bev_vehicle_control

Twist validation and explicit hardware lockout; no guessed actuator mapping.

See the [workspace guide](../../README.md) for setup and mode restrictions.

`scripts/command_policy.py` rejects non-finite and incompatible lateral/pivot commands. It grants no authority to move and does not infer an Ackermann model. Its `hardware_commands()` function always raises until a measured linkage model and transport exist.
