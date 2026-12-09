"""Versioned, bounded serial wire format. No ROS dependencies."""
from dataclasses import dataclass
import json
import re
import zlib

SENSORS = ('front_left', 'front_center', 'front_right', 'rear_left', 'rear_center', 'rear_right', 'left', 'right')
MAX_LINE = 256
U32 = 0xffffffff


@dataclass(frozen=True)
class Sweep:
    sequence: int
    timestamp_us: int
    sweep_us: int
    distance_mm: tuple[int, ...]
    valid: tuple[bool, ...]


def _unique(pairs: list) -> dict:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('duplicate JSON key')
    return result


def decode(line: bytes) -> Sweep:
    crc, _, payload = line.partition(b' ')
    if len(line) > MAX_LINE or not re.fullmatch(rb'[0-9a-fA-F]{8}', crc) or int(crc, 16) != zlib.crc32(payload):
        raise ValueError('invalid framing or checksum')
    data = json.loads(payload.decode('ascii'), object_pairs_hook=_unique)
    fields = {'version', 'sequence', 'timestamp_us', 'sweep_us', 'distance_mm', 'valid_mask'}
    if not isinstance(data, dict) or data.keys() != fields:
        raise ValueError('wrong schema')
    for name in fields - {'distance_mm'}:
        if type(data[name]) is not int or not 0 <= data[name] <= U32:
            raise ValueError(f'invalid {name}')
    if data['version'] != 1 or data['valid_mask'] > 255 or not data['sweep_us']:
        raise ValueError('unsupported version, mask or sweep time')
    values = data['distance_mm']
    if not isinstance(values, list) or len(values) != 8 or any(type(v) is not int or not 0 <= v <= 65535 for v in values):
        raise ValueError('expected eight uint16 distances')
    valid = tuple(bool(data['valid_mask'] & (1 << i)) for i in range(8))
    if any(flag != (v > 0) for v, flag in zip(values, valid)):
        raise ValueError('distance and validity disagree')
    return Sweep(data['sequence'], data['timestamp_us'], data['sweep_us'], tuple(values), valid)


class Framer:
    def __init__(self) -> None:
        self.buffer = bytearray()
        self.dropping = False

    def feed(self, data: bytes) -> list[bytes]:
        lines = []
        for char in data:
            if char == 10:
                if not self.dropping:
                    lines.append(bytes(self.buffer).removesuffix(b'\r'))
                else:
                    lines.append(b'')  # surface overflow as corruption
                self.buffer.clear()
                self.dropping = False
            elif not self.dropping:
                if len(self.buffer) == MAX_LINE:
                    self.buffer.clear()
                    self.dropping = True
                else:
                    self.buffer.append(char)
        return lines


def sequence_gap(previous: int, current: int) -> int:
    delta = (current - previous) & U32
    if not 0 < delta < 2**31:
        raise ValueError('duplicate or backward sequence; reconnect after device reset')
    return delta - 1
