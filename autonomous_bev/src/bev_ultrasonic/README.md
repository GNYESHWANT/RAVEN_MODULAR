# bev_ultrasonic

The `bridge` node decodes CRC-protected serial sweeps and publishes Range, aggregate and serial diagnostics. Configure `config/sensors.yaml` on a local copy and launch `ros2 launch bev_ultrasonic ultrasonic.launch.py sensor_config:=/absolute/sensors.yaml`. The supplied template rejects startup. Ordinary Range topics carry NaN for invalid returns; costmap observation topics omit invalid or max-range samples. No raw sensor is evidence of a free swept path.
