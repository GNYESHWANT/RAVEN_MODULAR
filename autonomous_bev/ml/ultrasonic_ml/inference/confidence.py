from math import isfinite


class Consensus:
    """Require repeated agreement; never delay withdrawal of a clear suggestion."""

    def __init__(self, observations: int) -> None:
        if observations < 1:
            raise ValueError('observations must be positive')
        self.observations = observations
        self.reset()

    def reset(self) -> None:
        self.previous, self.count = 'UNKNOWN', 0

    def update(self, label: str) -> str:
        if label == 'UNKNOWN':
            self.reset()
            return label
        self.count = self.count + 1 if label == self.previous else 1
        self.previous = label
        return label if self.count >= self.observations else 'UNKNOWN'


def acceptable(confidence: float, threshold: float) -> bool:
    return isfinite(confidence) and 0 <= threshold <= confidence <= 1
