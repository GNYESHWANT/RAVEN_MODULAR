from torch import Tensor, nn

CLASSES = ('road', 'grass', 'footpath', 'curb', 'building', 'boundary', 'other')


class RoadNet(nn.Module):
    """Small encoder-decoder; input dimensions must be divisible by four."""

    def __init__(self) -> None:
        super().__init__()
        self.layers = nn.Sequential(
            nn.Conv2d(3, 24, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(24, 48, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(48, 64, 3, padding=1), nn.ReLU(),
            nn.ConvTranspose2d(64, 32, 4, stride=2, padding=1), nn.ReLU(),
            nn.ConvTranspose2d(32, len(CLASSES), 4, stride=2, padding=1),
        )

    def forward(self, image: Tensor) -> Tensor:
        return self.layers(image)
