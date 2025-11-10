"""Application settings for the SurSutra backend."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

_ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


def _load_env_file() -> None:
    if not _ENV_PATH.exists():
        return
    for line in _ENV_PATH.read_text().splitlines():
        if not line or line.strip().startswith("#"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


@dataclass
class Settings:
    """Configuration values sourced from environment variables."""

    port: int
    artifacts_dir: Path
    enable_stable_audio: bool
    enable_ddsp: bool
    musicgen_checkpoint: str
    device: Literal["auto", "cpu", "cuda"]
    max_duration_sec: int
    post_chain_ceiling_dbfs: float

    def __post_init__(self) -> None:
        self.artifacts_dir = self.artifacts_dir.expanduser().resolve()
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)
        if self.max_duration_sec <= 0:
            raise ValueError("MAX_DURATION_SEC must be positive")

    @classmethod
    def load(cls) -> "Settings":
        _load_env_file()
        return cls(
            port=int(os.getenv("PORT", "8000")),
            artifacts_dir=Path(os.getenv("ARTIFACTS_DIR", "../artifacts")),
            enable_stable_audio=os.getenv("ENABLE_STABLE_AUDIO", "false").lower() == "true",
            enable_ddsp=os.getenv("ENABLE_DDSP", "true").lower() == "true",
            musicgen_checkpoint=os.getenv("MUSICGEN_CHECKPOINT", "facebook/musicgen-small"),
            device=os.getenv("DEVICE", "auto"),
            max_duration_sec=int(os.getenv("MAX_DURATION_SEC", "120")),
            post_chain_ceiling_dbfs=float(os.getenv("POST_CHAIN_CEILING_DBFS", "-0.8")),
        )


_SETTINGS: Settings | None = None


def get_settings() -> Settings:
    global _SETTINGS
    if _SETTINGS is None:
        _SETTINGS = Settings.load()
    return _SETTINGS

