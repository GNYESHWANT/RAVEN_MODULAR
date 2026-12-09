import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src/bev_ultrasonic'))
from bev_ultrasonic.protocol import Framer, decode, sequence_gap
from test_core import load


def encode(**changes):
    data = dict(version=1, sequence=9, timestamp_us=42000, sweep_us=20000, distance_mm=[300]*8, valid_mask=255)
    body = json.dumps(dict(data, **changes), separators=(',', ':')).encode()
    return f'{zlib.crc32(body):08x} '.encode()+body


class ProtocolTests(unittest.TestCase):
    def test_fragmentation_and_corruption(self):
        frame = encode()
        framer = Framer()
        self.assertEqual(framer.feed(frame[:15]), [])
        self.assertEqual(framer.feed(frame[15:] + b'\n' + b'x'*500 + b'\n' + frame + b'\n'), [frame, b'', frame])
        self.assertEqual(decode(frame).distance_mm, (300,)*8)
        for bad in (frame[:-2]+b'0}', encode(valid_mask=0), encode(distance_mm=[300]*7), encode(sequence=True), encode(version=2)):
            with self.assertRaises(ValueError):
                decode(bad)
        body = encode().partition(b' ')[2].replace(b'"version":1', b'"version":1,"version":1')
        with self.assertRaises(ValueError):
            decode(f'{zlib.crc32(body):08x} '.encode() + body)

    def test_sequence(self):
        self.assertEqual(sequence_gap(0xffffffff, 0), 0)
        self.assertEqual(sequence_gap(1, 4), 2)
        for bad in (4, 3):
            with self.assertRaises(ValueError):
                sequence_gap(4, bad)

    def test_braking_without_ml(self):
        p = load('range_policy', 'src/bev_safety/scripts/range_policy.py')
        with self.assertRaises(ValueError):
            p.stopping_distance(0, 1, 1, 1)
        threshold = p.stopping_distance(1, .5, .2, .1)
        self.assertAlmostEqual(threshold, 1.3)
        self.assertTrue(p.fault(1., .1, 4., threshold))
        self.assertTrue(p.fault(float('nan'), .1, 4., threshold))
        self.assertTrue(p.stale(2., 1., .5))

    @unittest.skipUnless(shutil.which('g++'), 'g++ not installed')
    def test_firmware_wire_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            firmware = ROOT/'firmware/arduino_ultrasonic/arduino_ultrasonic.ino'
            (out/'firmware_under_test.inc').write_text(firmware.read_text().replace('#include "sensor_config.h"', ''))
            fixture = ROOT/'tests/firmware'
            subprocess.run(['g++', '-std=c++11', '-Wall', '-Wextra', '-Werror', '-I', str(fixture), '-I', directory,
                            str(fixture/'harness.cpp'), '-o', str(out/'harness')], check=True)
            sample = decode(subprocess.check_output([out/'harness']).rstrip(b'\n'))
            self.assertEqual(sample.valid, (True, False, False, True, True, True, True, True))
            self.assertEqual(sample.distance_mm[:4], (102, 0, 0, 102))
