"""Generate a clearly marked fixture, never field evidence."""
import argparse
import csv
from pathlib import Path
import numpy as np
from ..inference.preprocessing import CLASSES
from .record_dataset import FIELDS


def generate(output: Path) -> None:
    rng = np.random.default_rng(42)
    with output.open('x', newline='') as stream:
        w = csv.writer(stream)
        w.writerow(FIELDS)
        for scenario in range(15):
            for index, label in enumerate(CLASSES):
                for sample in range(10):
                    d = rng.integers(1500, 2200, 8)
                    v = np.ones(8, dtype=int)
                    if index in (1, 5):
                        d[6:8] = rng.integers(140 if index == 5 else 510, 230 if index == 5 else 650, 2)
                    if index in (2, 3, 4):
                        d[{2: 6, 3: 7, 4: 1}[index]] = rng.integers(110, 250)
                    if index == 6:
                        slot = int(rng.integers(0, 8))
                        d[slot], v[slot] = 0, 0
                    w.writerow(((sample+1)*10**8, f'synthetic_{scenario}_{index}', 'synthetic_fixture_v1',
                                f'fixture_{scenario}', 'synthetic', *d, *v, label))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('output', type=Path)
    generate(p.parse_args().output)
