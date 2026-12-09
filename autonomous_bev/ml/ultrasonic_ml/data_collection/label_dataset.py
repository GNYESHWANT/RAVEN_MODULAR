import argparse
from pathlib import Path
import pandas as pd
from ..inference.preprocessing import CLASSES, FLAGS


def main() -> None:
    p = argparse.ArgumentParser(description='Manually label a homogeneous recording, not from model predictions')
    p.add_argument('recording', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--label', choices=CLASSES, required=True)
    a = p.parse_args()
    data = pd.read_csv(a.recording)
    if data.empty or data.session_id.nunique() != 1:
        p.error('label one homogeneous session at a time')
    data['label'] = a.label
    data.loc[~data[list(FLAGS)].eq(1).all(axis=1), 'label'] = 'UNKNOWN'
    data.to_csv(a.output, index=False, mode='x')


if __name__ == '__main__':
    main()
