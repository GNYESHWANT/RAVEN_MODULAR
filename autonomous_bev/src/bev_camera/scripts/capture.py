#!/usr/bin/env python3
import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image


class Camera(Node):
    def __init__(self) -> None:
        super().__init__('camera_capture')
        side = self.declare_parameter('side', 'front').value
        device = self.declare_parameter('device', '').value
        if side not in ('front', 'rear', 'left', 'right') or not device:
            raise ValueError('supply a camera side and device path')
        self.capture = cv2.VideoCapture(device, cv2.CAP_V4L2)
        if not self.capture.isOpened():
            self.capture.release()
            raise RuntimeError(f'cannot open {device}')
        self.bridge = CvBridge()
        self.frame = f'camera_{side}'
        self.publisher = self.create_publisher(Image, f'/camera/{side}/image_raw', qos_profile_sensor_data)
        self.create_timer(1/15, self.publish_frame)

    def publish_frame(self) -> None:
        ok, frame = self.capture.read()
        if not ok:
            self.get_logger().warning('Camera read failed', throttle_duration_sec=5.)
            return
        message = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = self.frame
        self.publisher.publish(message)


if __name__ == '__main__':
    rclpy.init()
    node = None
    try:
        node = Camera()
        rclpy.spin(node)
    finally:
        if node is not None:
            node.capture.release()
            node.destroy_node()
        rclpy.try_shutdown()
