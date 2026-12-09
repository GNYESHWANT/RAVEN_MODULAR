import argparse
from pathlib import Path
import torch
from torch.utils.data import DataLoader
from .dataset import RoadDataset
from .model import CLASSES, RoadNet


@torch.inference_mode()
def metrics(model: RoadNet, loader: DataLoader, device: str) -> dict:
    model.eval()
    n = len(CLASSES)
    counts = torch.zeros((n, n), dtype=torch.long)
    for images, masks in loader:
        predicted = model(images.to(device)).argmax(1).cpu()
        counts += torch.bincount((masks * n + predicted).flatten(), minlength=n*n).reshape(n, n)
    tp = counts.diag()
    actual, predicted = counts.sum(1), counts.sum(0)
    union = actual + predicted - tp
    def ratio(a: torch.Tensor, b: torch.Tensor) -> list:
        return [float(x/y) if y else None for x, y in zip(a, b)]
    return {'mean_iou': (tp[union > 0] / union[union > 0]).mean().item(),
            'classes': dict(zip(CLASSES, map(list, zip(ratio(tp, union), ratio(tp, predicted), ratio(tp, actual)))))}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('dataset', type=Path)
    p.add_argument('checkpoint', type=Path)
    p.add_argument('--epochs', type=int, default=10)
    p.add_argument('--device', default='cpu')
    p.add_argument('--seed', type=int, default=42)
    args = p.parse_args()
    if args.epochs < 1:
        p.error('epochs must be positive')
    torch.manual_seed(args.seed)
    train, val, test = [RoadDataset(args.dataset, split, split == 'train') for split in ('train', 'val', 'test')]
    if len(set(train.ids + val.ids + test.ids)) != len(train) + len(val) + len(test):
        p.error('sample IDs overlap between splits')
    model = RoadNet().to(args.device)
    optimizer = torch.optim.AdamW(model.parameters())
    best = -1.
    args.checkpoint.parent.mkdir(parents=True, exist_ok=True)
    for epoch in range(args.epochs):
        model.train()
        losses = []
        for x, y in DataLoader(train, batch_size=4, shuffle=True):
            optimizer.zero_grad()
            loss = torch.nn.functional.cross_entropy(model(x.to(args.device)), y.to(args.device))
            loss.backward()
            optimizer.step()
            losses.append(loss.item())
        scores = metrics(model, DataLoader(val, batch_size=4), args.device)
        print({'epoch': epoch + 1, 'train_loss': sum(losses)/len(losses), **scores})
        if scores['mean_iou'] > best:
            best = scores['mean_iou']
            torch.save(model.state_dict(), args.checkpoint)


if __name__ == '__main__':
    main()
