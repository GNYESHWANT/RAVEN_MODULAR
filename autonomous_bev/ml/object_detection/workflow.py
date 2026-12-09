import argparse
from pathlib import Path
from ultralytics import YOLO


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['train', 'evaluate', 'predict'])
    p.add_argument('weights', type=Path, help='trusted local pretrained or fine-tuned checkpoint')
    p.add_argument('input', type=Path, help='dataset YAML or prediction image')
    p.add_argument('--epochs', type=int, default=30)
    p.add_argument('--confidence', type=float, default=.25)
    a = p.parse_args()
    if not a.weights.is_file() or not a.input.is_file() or a.epochs < 1 or not 0 < a.confidence < 1:
        p.error('provide existing files and valid epochs/confidence')
    model = YOLO(str(a.weights))
    if a.mode == 'train':
        model.train(data=str(a.input.resolve()), epochs=a.epochs, seed=42)
    elif a.mode == 'evaluate':
        model.val(data=str(a.input.resolve()), split='test')
    else:
        for output in model.predict(source=str(a.input), conf=a.confidence, save=True, stream=True):
            print(output.speed)


if __name__ == '__main__':
    main()
