"""Minimal pyloudnorm stub."""

class Meter:
    def __init__(self, sample_rate: int) -> None:
        self.sample_rate = sample_rate

    def integrated_loudness(self, signal) -> float:
        return -14.0

