# Hardware verification gate

- Inspect the linked steering mechanism, identify steered axle(s), identify driven wheels, and measure angle/actuator travel curves in both directions including backlash and end stops. Do not force one steering motor against the other.
- Record measured loaded rolling radius, wheel separation reference points, mass, inertias, suspension geometry and feedback limits in the configuration before creating a dynamic model.
- Obtain motor driver protocol and verified feedback semantics, braking modes, current/temperature limits, encoder resolution and direction. Never infer a driver transport. Verify with the driven wheels unloaded and a reviewed independent stop available.
- Verify independent physical emergency stop, fault-latched braking strategy, watchdog on loss of command/telemetry and validated manual reset with a qualified reviewer. Software stop diagnostic is not this function.
- Verify IMU alignment and covariances, wheel scale, USB frame timing and calibrated optics/extrinsics. Measure coverage and blind spots of ultrasound and validate crosstalk and stale/frozen sensor handling. Do not synthesize a laser scan.
- Before any closed-loop driving, validate a measured kinematic model, steering synchronisation, actuator rate/position limits, planner compatibility and fault injection in simulation. Conduct controlled site validation only after formal review.
