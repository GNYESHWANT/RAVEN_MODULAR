#!/usr/bin/env python3
from math import isfinite

SENSORS = ('front_left', 'front_center', 'front_right', 'rear_left', 'rear_center', 'rear_right', 'left', 'right')


def fault(distance: float, minimum: float, maximum: float, threshold: float) -> bool:
    return (not all(map(isfinite, (distance, minimum, maximum, threshold)))
            or not 0 <= minimum < maximum or not minimum <= distance <= maximum
            or distance <= threshold)


def stale(now: float, last: float | None, timeout: float) -> bool:
    return last is None or not 0 <= now - last <= timeout
