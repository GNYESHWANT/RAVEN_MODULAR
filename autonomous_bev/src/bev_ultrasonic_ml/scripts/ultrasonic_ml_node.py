#!/usr/bin/env python3
from math import isfinite
from pathlib import Path
from time import monotonic

import yaml
import rclpy
from bev_ultrasonic_msgs.msg import UltrasonicArray
from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import Float32, String
from ultrasonic_ml.inference.confidence import Consensus
from ultrasonic_ml.inference.geometry import local_clearance
from ultrasonic_ml.inference.predict import load_artifact, predict


class Perception(Node):
    def __init__(self) -> None:
        super().__init__('ultrasonic_ml')
        model_path = self.declare_parameter('model', '').value
        self.config_id = self.declare_parameter('configuration_id', '').value
        allow_synthetic = self.declare_parameter('allow_synthetic', False).value
        if not model_path or not self.config_id:
            raise ValueError('set trusted model path and installation ID')
        artifact = load_artifact(model_path, self.config_id, allow_synthetic)
        self.model, self.origin = artifact['model'], artifact['data_origin']
        self.threshold = self.declare_parameter('confidence_threshold', .8).value
        self.timeout = self.declare_parameter('timeout_s', 1.).value
        self.margin = self.declare_parameter('side_margin_m', 0.).value
        if not (0 < self.threshold <= 1 and isfinite(self.timeout) and self.timeout > 0):
            raise ValueError('invalid confidence threshold or timeout')
        path = self.declare_parameter('mounts_file', '').value
        self.mounts = None
        if path:
            file = yaml.safe_load(Path(path).read_text())
            if not isinstance(file, dict) or file.get('configuration_id') != self.config_id:
                raise ValueError('mount configuration ID mismatch')
            self.mounts = file.get('mounts')
        self.filter = Consensus(self.declare_parameter('confirm_observations', 3).value)
        self.last = None
        self.sequence = None
        prefix = '/bev/perception/ultrasonic_'
        self.label = self.create_publisher(String, prefix + 'class', 10)
        self.confidence = self.create_publisher(Float32, prefix + 'confidence', 10)
        self.diagnostics = self.create_publisher(DiagnosticArray, prefix + 'status', 10)
        self.create_subscription(UltrasonicArray, '/ultrasonic/array', self.observe, qos_profile_sensor_data)
        self.create_timer(.1, self.watchdog)
        self.publish('UNKNOWN', 0., 'waiting for input')

    def observe(self, message: UltrasonicArray) -> None:
        try:
            stamp_ns = message.header.stamp.sec * 10**9 + message.header.stamp.nanosec
            age_s = (self.get_clock().now().nanoseconds - stamp_ns) / 1e9
            if message.configuration_id != self.config_id or not 0 <= age_s <= self.timeout:
                raise ValueError('wrong configuration or stale receipt stamp')
            if any(status != (0 if valid else 1) for status, valid in zip(message.status, message.valid)):
                raise ValueError('sensor validity/status mismatch')
            if self.sequence is not None:
                delta = (message.sequence - self.sequence) & 0xffffffff
                if not 0 < delta < 2**31:
                    raise ValueError('duplicate or out-of-order sample')
                if delta != 1:
                    self.filter.reset()
            self.sequence = message.sequence
            self.last = monotonic()
            raw, probability = predict(self.model, message.distance_mm, message.valid, self.threshold)
            geometry, upper = local_clearance(message.distance_mm, message.valid, self.mounts, self.margin)
            confirmed = self.filter.update(raw)
            # Side echoes alone never validate the forward swept body envelope.
            label = 'UNKNOWN' if confirmed == 'CLEAR_PATH' else confirmed
            detail = f'raw={raw}; geometry={geometry}; local_return_span_upper_m={upper}; traversability=unverified'
            self.publish(label, probability if label != 'UNKNOWN' else 0., detail)
        except (ValueError, TypeError, RuntimeError) as exc:
            self.filter.reset()
            self.publish('UNKNOWN', 0., str(exc))

    def watchdog(self) -> None:
        if self.last is None or monotonic() - self.last > self.timeout:
            self.filter.reset()
            self.sequence = None
            self.publish('UNKNOWN', 0., 'array missing or stale')

    def publish(self, label: str, confidence: float, detail: str) -> None:
        self.label.publish(String(data=label))
        self.confidence.publish(Float32(data=confidence))
        message = DiagnosticArray()
        message.header.stamp = self.get_clock().now().to_msg()
        status = DiagnosticStatus(name='ultrasonic/perception', hardware_id=self.config_id,
                                  level=DiagnosticStatus.WARN if label == 'UNKNOWN' else DiagnosticStatus.OK,
                                  message=detail, values=[KeyValue(key='data_origin', value=self.origin)])
        message.status = [status]
        self.diagnostics.publish(message)


def main() -> None:
    rclpy.init()
    node = None
    try:
        node = Perception()
        rclpy.spin(node)
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
