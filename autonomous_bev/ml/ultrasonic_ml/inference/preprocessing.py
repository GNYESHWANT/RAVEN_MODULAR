import numpy as np

CLASSES = ('CLEAR_PATH', 'NARROW_PASSAGE', 'LEFT_CLEARANCE_LOW', 'RIGHT_CLEARANCE_LOW',
           'FRONT_BLOCKED', 'PASSAGE_NOT_TRAVERSABLE', 'UNKNOWN')
DISTANCES = tuple(f'distance_{i}_mm' for i in range(8))
FLAGS = tuple(f'valid_{i}' for i in range(8))


def features(distance, valid) -> np.ndarray:
    d, v = np.asarray(distance, dtype=float), np.asarray(valid, dtype=float)
    if d.ndim not in (1, 2) or d.shape != v.shape or d.shape[-1] != 8:
        raise ValueError('expected matched 8-channel features')
    if (not np.isin(v, [0, 1]).all() or not np.isfinite(d).all() or (d < 0).any()
            or (d > 65535).any() or (d != np.floor(d)).any() or ((d > 0) != (v == 1)).any()):
        raise ValueError('invalid distance or validity encoding')
    return np.concatenate((d / 1000, v), axis=-1)
