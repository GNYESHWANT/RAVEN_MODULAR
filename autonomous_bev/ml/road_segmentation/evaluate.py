import argparse
import json
from pathlib import Path
import torch
from torch.utils.data import DataLoader
from .dataset import RoadDataset
from .model import RoadNet
from .train import metrics


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('dataset', type=Path)
    p.add_argument('checkpoint')
    args = p.parse_args()
    model = RoadNet()
    model.load_state_dict(torch.load(args.checkpoint, map_location='cpu', weights_only=True))
    print(json.dumps(metrics(model, DataLoader(RoadDataset(args.dataset, 'test'), batch_size=4), 'cpu'), indent=2))


if __name__ == '__main__':
    main()
