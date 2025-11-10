"""Local filesystem storage utilities."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict


@dataclass
class StoredArtifacts:
    job_id: str
    mix_wav: Path
    mix_mp3: Path
    stems: Dict[str, Path]
    lufs: float
    seed: int


class LocalStore:
    """Manage artifact directories and relative URLs."""

    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def prepare_job_dir(self, job_id: str) -> Path:
        job_dir = self.base_dir / job_id
        job_dir.mkdir(parents=True, exist_ok=True)
        return job_dir

    def to_url(self, path: Path) -> str:
        rel = path.relative_to(self.base_dir)
        return f"/artifacts/{rel.as_posix()}"

