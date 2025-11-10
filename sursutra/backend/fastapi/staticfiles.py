"""Static files helper."""
from __future__ import annotations

from pathlib import Path


class StaticFiles:
    def __init__(self, directory: str) -> None:
        self.directory = Path(directory)

