#!/usr/bin/env python3
from math import isfinite
from time import monotonic
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from sensor_msgs.msg import Range
from std_msgs.msg import Bool
from range_policy import SENSORS, fault, stale


class Supervisor(Node):
    def __init__(self) -> None:
        super().__init__('range_supervisor')
        self.threshold = self.declare_parameter('stop_distance_m', .8).value
        self.timeout = self.declare_parameter('timeout_s', .5).value
        if not all(isfinite(x) and x > 0 for x in (self.threshold, self.timeout)):
            raise ValueError('invalid diagnostic thresholds')
        self.seen: dict[str, float] = {}
        self.started = monotonic()
        self.latched = False
        self.out = self.create_publisher(Bool, '/vehicle/emergency_stop', QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        for sensor in SENSORS:
            self.create_subscription(Range, f'/ultrasonic/{sensor}', lambda msg, key=sensor: self.observe(key, msg), qos_profile_sensor_data)
        self.create_timer(.05, self.check)
        self.out.publish(Bool(data=True))

    def observe(self, key: str, message: Range) -> None:
        self.seen[key] = monotonic()
        if fault(message.range, message.min_range, message.max_range, self.threshold):
            self.latched = True
            self.check()

    def check(self) -> None:
        now = monotonic()
        missing = any(stale(now, self.seen.get(key), self.timeout) for key in SENSORS)
        if missing and now - self.started >= self.timeout:
            self.latched = True
        self.out.publish(Bool(data=self.latched or missing))


if __name__ == '__main__':
    rclpy.init()
    try:
        rclpy.spin(Supervisor())
    finally:
        rclpy.try_shutdown()
