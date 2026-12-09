"""Validate a versioned trusted artifact before copying it to deployment media."""
import argparse
from pathlib import Path
import shutil
from ..inference.predict import load_artifact


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('model', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--configuration-id', required=True)
    a = p.parse_args()
    load_artifact(a.model, a.configuration_id)
    shutil.copyfile(a.model, a.output)


if __name__ == '__main__':
    main()
