#!/usr/bin/env python3
import cv2
import rclpy
import torch
from cv_bridge import CvBridge
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image


class Segment(Node):
    def __init__(self) -> None:
        super().__init__('road_segmentation')
        self.model = torch.jit.load(self.declare_parameter('model', '').value, map_location='cpu').eval()
        self.bridge = CvBridge()
        self.out = self.create_publisher(Image, '/perception/road_classes', qos_profile_sensor_data)
        self.create_subscription(Image, '/camera/front/image_raw', self.predict, qos_profile_sensor_data)

    @torch.inference_mode()
    def predict(self, message: Image) -> None:
        try:
            image = self.bridge.imgmsg_to_cv2(message, desired_encoding='bgr8')
            rgb = cv2.cvtColor(cv2.resize(image, (320, 192)), cv2.COLOR_BGR2RGB)
            x = torch.from_numpy(rgb.transpose(2, 0, 1).copy()).float()[None] / 255
            mask = self.model(x).argmax(1)[0].byte().numpy()
            mask = cv2.resize(mask, (image.shape[1], image.shape[0]), interpolation=cv2.INTER_NEAREST)
            result = self.bridge.cv2_to_imgmsg(mask, encoding='mono8')
            result.header = message.header
            self.out.publish(result)
        except (RuntimeError, ValueError, cv2.error) as exc:
            self.get_logger().error(str(exc), throttle_duration_sec=5.)


if __name__ == '__main__':
    rclpy.init()
    try:
        rclpy.spin(Segment())
    finally:
        rclpy.try_shutdown()
