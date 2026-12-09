from pathlib import Path
import cv2
import numpy as np
import torch
from torch.utils.data import Dataset
from .model import CLASSES


def preprocess(bgr: np.ndarray) -> torch.Tensor:
    rgb = cv2.cvtColor(cv2.resize(bgr, (320, 192)), cv2.COLOR_BGR2RGB)
    return torch.from_numpy(rgb.transpose(2, 0, 1).copy()).float() / 255


class RoadDataset(Dataset):
    def __init__(self, root: Path, split: str, augment: bool = False) -> None:
        self.root = root
        self.augment = augment
        self.ids = (root / f'{split}.txt').read_text().split()
        if not self.ids or len(set(self.ids)) != len(self.ids):
            raise ValueError(f'{split} must contain unique, nonempty sample IDs')
        if any(not name.isascii() or not name.replace('_', '').replace('-', '').isalnum() for name in self.ids):
            raise ValueError('invalid sample ID')

    def __len__(self) -> int:
        return len(self.ids)

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor]:
        name = self.ids[index]
        image = cv2.imread(str(self.root / 'images' / f'{name}.jpg'))
        mask = cv2.imread(str(self.root / 'annotations' / f'{name}.png'), cv2.IMREAD_UNCHANGED)
        if image is None or mask is None or mask.ndim != 2 or image.shape[:2] != mask.shape:
            raise ValueError(f'invalid image/mask pair: {name}')
        if mask.dtype != np.uint8 or np.any(mask >= len(CLASSES)):
            raise ValueError(f'invalid class IDs: {name}')
        x = preprocess(image)
        y = torch.from_numpy(cv2.resize(mask, (320, 192), interpolation=cv2.INTER_NEAREST)).long()
        if self.augment and torch.rand(()).item() < .5:
            x, y = x.flip(-1), y.flip(-1)
        return x, y
