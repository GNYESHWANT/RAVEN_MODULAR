from math import isfinite
from time import monotonic

import rclpy
import serial
from bev_ultrasonic_msgs.msg import UltrasonicArray
from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Range

from .protocol import Framer, SENSORS, decode, sequence_gap


class Bridge(Node):
    def __init__(self) -> None:
        super().__init__('ultrasonic_bridge')
        self.port = self.declare_parameter('port', '').value
        self.baud = self.declare_parameter('baud', 115200).value
        self.configuration = self.declare_parameter('configuration_id', '').value
        self.timeout = self.declare_parameter('timeout_s', 1.).value
        self.sweep_limit = self.declare_parameter('max_sweep_us', 0).value
        self.frames = self.declare_parameter('frames', [''] * 8).value
        self.minimum = self.declare_parameter('min_mm', [0] * 8).value
        self.maximum = self.declare_parameter('max_mm', [0] * 8).value
        self.fov = self.declare_parameter('fov_rad', [0.] * 8).value
        if (not self.port or not self.configuration or self.baud <= 0 or self.sweep_limit <= 0
                or not isfinite(self.timeout) or self.timeout <= 0
                or not all(len(x) == 8 for x in (self.frames, self.minimum, self.maximum, self.fov))
                or len(set(self.frames)) != 8 or not all(self.frames)
                or not all(0 < a < b <= 65535 and 0 < f <= 3.141593
                           for a, b, f in zip(self.minimum, self.maximum, self.fov))):
            raise ValueError('set port, configuration ID, timing and eight measured sensor configurations')
        self.serial = None
        self.framer = Framer()
        self.sequence = None
        self.last_good = None
        self.next_open = 0.
        self.errors = self.gaps = 0
        self.detail = 'waiting for first sweep'
        self.ranges = [self.create_publisher(Range, '/ultrasonic/' + key, qos_profile_sensor_data) for key in SENSORS]
        self.observations = [self.create_publisher(Range, '/ultrasonic/observations/' + key, qos_profile_sensor_data)
                             for key in SENSORS]
        self.array = self.create_publisher(UltrasonicArray, '/ultrasonic/array', qos_profile_sensor_data)
        self.status = self.create_publisher(DiagnosticArray, '/ultrasonic/status', 10)
        self.create_timer(.01, self.poll)
        self.create_timer(.2, self.diagnose)

    def poll(self) -> None:
        now = monotonic()
        try:
            if self.serial is None:
                if now < self.next_open:
                    return
                self.serial = serial.Serial(self.port, self.baud, timeout=0, write_timeout=0)
                self.serial.reset_input_buffer()
                self.framer = Framer()
                self.sequence = self.last_good = None
            lines = self.framer.feed(self.serial.read(512))
            if len(lines) > 1:
                # Queued frames have ambiguous receipt ages; do not replay them as fresh.
                self.errors += len(lines)
                self.last_good = None
                self.detail = 'queued or delayed frames dropped'
                return
            for line in lines:
                try:
                    sample = decode(line)
                    if sample.sweep_us > self.sweep_limit:
                        raise ValueError('acquisition exceeded configured sweep limit')
                    if self.sequence is not None:
                        gap = sequence_gap(self.sequence, sample.sequence)
                        self.gaps += gap
                        self.sequence = sample.sequence
                        if gap:
                            raise ValueError('sequence gap; first post-gap sample dropped')
                    self.sequence = sample.sequence
                    self.publish_sample(sample)
                except (ValueError, RecursionError) as exc:
                    self.errors += 1
                    self.last_good = None
                    self.detail = str(exc)
        except (serial.SerialException, OSError) as exc:
            self.detail = str(exc)
            self.last_good = None
            if self.serial is not None:
                self.serial.close()
            self.serial = None
            self.next_open = now + 1.

    def publish_sample(self, sample) -> None:
        message = UltrasonicArray()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = 'base_link'
        message.configuration_id = self.configuration
        message.sequence, message.timestamp_us, message.sweep_us = sample.sequence, sample.timestamp_us, sample.sweep_us
        valid = [v and lo <= d <= hi for v, lo, hi, d in zip(sample.valid, self.minimum, self.maximum, sample.distance_mm)]
        message.valid = valid
        message.distance_mm = [d if v else 0 for d, v in zip(sample.distance_mm, valid)]
        message.status = [UltrasonicArray.OK if v else UltrasonicArray.INVALID for v in valid]
        for i, publisher in enumerate(self.ranges):
            reading = Range()
            reading.header.stamp = message.header.stamp
            reading.header.frame_id = self.frames[i]
            reading.radiation_type = Range.ULTRASOUND
            reading.min_range = self.minimum[i] / 1000
            reading.max_range = self.maximum[i] / 1000
            reading.field_of_view = self.fov[i]
            reading.range = message.distance_mm[i] / 1000 if valid[i] else float('nan')
            publisher.publish(reading)
            if valid[i] and message.distance_mm[i] < self.maximum[i]:
                self.observations[i].publish(reading)
        self.array.publish(message)
        self.last_good = monotonic()
        self.detail = 'receiving' if all(valid) else 'invalid echoes'

    def diagnose(self) -> None:
        message = DiagnosticArray()
        message.header.stamp = self.get_clock().now().to_msg()
        status = DiagnosticStatus(name='ultrasonic/serial', hardware_id=self.configuration)
        stale = self.last_good is None or monotonic() - self.last_good > self.timeout
        status.level = DiagnosticStatus.ERROR if stale else (DiagnosticStatus.OK if self.detail == 'receiving' else DiagnosticStatus.WARN)
        status.message = 'no recent accepted sweep: ' + self.detail if stale else self.detail
        status.values = [KeyValue(key='errors', value=str(self.errors)), KeyValue(key='missing_sequences', value=str(self.gaps))]
        message.status = [status]
        self.status.publish(message)


def main() -> None:
    rclpy.init()
    node = None
    try:
        node = Bridge()
        rclpy.spin(node)
    finally:
        if node is not None:
            if node.serial is not None:
                node.serial.close()
            node.destroy_node()
        rclpy.try_shutdown()
