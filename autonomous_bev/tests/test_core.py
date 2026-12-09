import importlib.util
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CoreTests(unittest.TestCase):
    def test_range_fails_closed(self):
        policy = load('range_policy', 'src/bev_safety/scripts/range_policy.py')
        for bad in (float('inf'), float('nan'), -.1, .4, 5.1):
            self.assertTrue(policy.fault(bad, .1, 5., .8))
        self.assertFalse(policy.fault(1., .1, 5., .8))
        self.assertTrue(policy.stale(2., None, .5))
        self.assertTrue(policy.stale(2., 1., .5))
        self.assertFalse(policy.stale(2., 1.9, .5))

    def test_command_policy(self):
        policy = load('command_policy', 'src/bev_vehicle_control/scripts/command_policy.py')
        for twist in ((0, 0, 1), (1, 1, 0), (float('nan'), 0, 0)):
            with self.assertRaises(ValueError):
                policy.validate_twist(*twist)
        policy.validate_twist(1, 0, .2)
        with self.assertRaises(RuntimeError):
            policy.hardware_commands()

    def test_xml_and_envelope(self):
        packages = list(ROOT.glob('src/*/package.xml'))
        self.assertTrue({'bev_bringup', 'bev_safety', 'bev_ultrasonic', 'bev_ultrasonic_msgs',
                         'bev_ultrasonic_ml', 'bev_navigation_ultrasonic'} <= {p.parent.name for p in packages})
        for path in packages + [ROOT / 'simulation/community.world']:
            ET.parse(path)
        robot = ET.parse(ROOT / 'src/bev_description/urdf/bev.urdf.xacro')
        self.assertEqual(robot.find('.//box').attrib['size'].split()[:2], ['3.221', '1.571'])
