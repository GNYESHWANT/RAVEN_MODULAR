#!/usr/bin/env python3
from math import isfinite

SENSORS = ('front_left', 'front_center', 'front_right', 'rear_left', 'rear_center', 'rear_right', 'left', 'right')


def fault(distance: float, minimum: float, maximum: float, threshold: float) -> bool:
    return (not all(map(isfinite, (distance, minimum, maximum, threshold)))
            or not 0 <= minimum < maximum or not minimum <= distance <= maximum
            or distance <= threshold)


def stale(now: float, last: float | None, timeout: float) -> bool:
    return last is None or not 0 <= now - last <= timeout


def stopping_distance(speed_mps: float, braking_mps2: float, latency_s: float, margin_m: float) -> float:
    """Conservative input envelope; measurements must come from an external review."""
    if not all(isfinite(x) and x > 0 for x in (speed_mps, braking_mps2, latency_s, margin_m)):
        raise ValueError('measured speed, minimum deceleration, maximum latency and margin required')
    distance = speed_mps * latency_s + speed_mps**2 / (2 * braking_mps2) + margin_m
    if not isfinite(distance):
        raise ValueError('stopping distance overflow')
    return distance
