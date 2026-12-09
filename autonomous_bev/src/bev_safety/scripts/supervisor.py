#!/usr/bin/env python3
from math import isfinite
from time import monotonic
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from sensor_msgs.msg import Range
from std_msgs.msg import Bool
from range_policy import SENSORS, fault, stale, stopping_distance


class Supervisor(Node):
    def __init__(self) -> None:
        super().__init__('range_supervisor')
        self.threshold = self.declare_parameter('stop_distance_m', .8).value
        self.timeout = self.declare_parameter('timeout_s', .5).value
        if not all(isfinite(x) and x > 0 for x in (self.threshold, self.timeout)):
            raise ValueError('invalid diagnostic thresholds')
        self.strict = self.declare_parameter('require_measured_stop_profile', False).value
        self.profile_ready = not self.strict
        if self.strict:
            speed, braking, latency, margin = (self.declare_parameter(k, 0.).value for k in (
                'measured_max_speed_mps', 'measured_min_deceleration_mps2',
                'measured_max_latency_s', 'measured_stop_margin_m'))
            try:
                self.threshold = stopping_distance(speed, braking, latency, margin)
                self.profile_ready = latency >= self.timeout
            except (ValueError, OverflowError):
                pass
            if not self.profile_ready:
                self.get_logger().error('stop asserted: missing measured latency/braking profile')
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
        stamp = message.header.stamp.sec * 10**9 + message.header.stamp.nanosec
        age_s = (self.get_clock().now().nanoseconds - stamp) / 1e9
        if ((self.strict and (stamp == 0 or not 0 <= age_s <= self.timeout))
                or message.max_range <= self.threshold
                or fault(message.range, message.min_range, message.max_range, self.threshold)):
            self.latched = True
            self.check()

    def check(self) -> None:
        now = monotonic()
        missing = any(stale(now, self.seen.get(key), self.timeout) for key in SENSORS)
        if missing and now - self.started >= self.timeout:
            self.latched = True
        self.out.publish(Bool(data=not self.profile_ready or self.latched or missing))


if __name__ == '__main__':
    rclpy.init()
    try:
        rclpy.spin(Supervisor())
    finally:
        rclpy.try_shutdown()
