import argparse
import matplotlib.pyplot as plt
import pandas as pd
from ..inference.preprocessing import DISTANCES, FLAGS


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('recording')
    p.add_argument('output')
    a = p.parse_args()
    data = pd.read_csv(a.recording)
    for i, (distance, valid) in enumerate(zip(DISTANCES, FLAGS)):
        plt.plot(data[distance].where(data[valid] == 1), label=f'slot {i}')
    plt.xlabel('Sweep index')
    plt.ylabel('Distance (mm); gaps are invalid')
    plt.legend()
    plt.savefig(a.output)


if __name__ == '__main__':
    main()
