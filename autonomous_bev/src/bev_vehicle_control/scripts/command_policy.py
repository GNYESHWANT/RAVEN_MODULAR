#!/usr/bin/env python3
"""Boundary only: validation never grants hardware authority."""
from math import isfinite


def validate_twist(linear_x: float, linear_y: float, yaw_rate: float) -> None:
    if not all(map(isfinite, (linear_x, linear_y, yaw_rate))):
        raise ValueError("non-finite twist")
    if linear_y != 0 or (linear_x == 0 and yaw_rate != 0):
        raise ValueError("lateral velocity and pivot turns are not supported")


def hardware_commands() -> None:
    raise RuntimeError("No verified linkage, actuator limits or driver transport")
