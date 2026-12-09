import argparse
import csv
from pathlib import Path

from ..inference.preprocessing import DISTANCES, FLAGS, features

FIELDS = ('timestamp_ns', 'session_id', 'configuration_id', 'scenario_id', 'data_origin', *DISTANCES, *FLAGS, 'label')


def main() -> None:
    import rclpy
    from bev_ultrasonic_msgs.msg import UltrasonicArray
    from rclpy.node import Node
    from rclpy.qos import qos_profile_sensor_data

    p = argparse.ArgumentParser()
    p.add_argument('output', type=Path)
    p.add_argument('--session', required=True)
    p.add_argument('--scenario', required=True)
    p.add_argument('--configuration', required=True)
    a = p.parse_args()
    with a.output.open('x', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(FIELDS)
        rclpy.init()
        node = Node('ultrasonic_dataset_recorder')
        def record(msg):
            if msg.configuration_id != a.configuration:
                node.get_logger().error('configuration mismatch; skipping data', throttle_duration_sec=5.)
                return
            try:
                features(msg.distance_mm, msg.valid)
            except ValueError:
                return
            ts = msg.header.stamp.sec*10**9 + msg.header.stamp.nanosec
            writer.writerow((ts, a.session, a.configuration, a.scenario, 'real', *msg.distance_mm, *(int(x) for x in msg.valid), ''))
            stream.flush()
        node.create_subscription(UltrasonicArray, '/ultrasonic/array', record, qos_profile_sensor_data)
        try:
            rclpy.spin(node)
        except KeyboardInterrupt:
            pass
        finally:
            node.destroy_node()
            rclpy.try_shutdown()


if __name__ == '__main__':
    main()
