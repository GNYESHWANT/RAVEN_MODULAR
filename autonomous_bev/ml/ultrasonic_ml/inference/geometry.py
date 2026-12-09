"""Local side clearance interval. Sparse sonar cannot certify a swept path."""
from math import cos, isfinite, pi, sin

WIDTH_M = 1.571


def local_clearance(distance, valid, mounts, margin_m: float) -> tuple[str, float | None]:
    """Use two measured side mounts only; return the local span's upper bound.

    This compares observed side returns, not a reconstructed road width. A wide
    sample never infers forward clearance or traversability.
    """
    if not isinstance(mounts, dict) or not isfinite(margin_m) or margin_m <= 0:
        return 'uncalibrated', None
    bounds = []
    for name, index, sign in [('left', 6, 1), ('right', 7, -1)]:
        p = mounts.get(name)
        if not isinstance(p, dict) or not valid[index]:
            return 'uncalibrated_or_invalid', None
        try:
            x, y, yaw, fov = [float(p[key]) for key in ('x_m', 'y_m', 'yaw_rad', 'fov_rad')]
        except (KeyError, TypeError, ValueError):
            return 'uncalibrated', None
        if not all(map(isfinite, (x, y, yaw, fov))) or not 0 < fov < pi:
            return 'uncalibrated', None
        # Reject non-lateral beams. Includes the principal-axis angle when within the cone.
        angle = (yaw - sign * pi/2 + pi) % (2*pi) - pi
        if abs(angle) + fov/2 >= pi/2:
            return 'not_lateral', None
        d = distance[index]/1000
        low = sign*y + d*cos(abs(angle) + fov/2)
        high = sign*y + d*cos(max(0., abs(angle) - fov/2))
        x_span = d * sin(abs(angle) + fov/2)
        bounds.append((low, high, x-x_span, x+x_span))
    left, right = bounds
    upper = left[1] + right[1]
    side_required = WIDTH_M/2 + margin_m
    if left[1] < side_required or right[1] < side_required:
        return 'observed_side_clearance_low', upper
    if max(left[2], right[2]) > min(left[3], right[3]):
        return 'returns_not_colocated', None
    return 'local_margin_observed_only' if min(left[0], right[0]) >= side_required else 'ambiguous', upper
