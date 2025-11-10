"""Filesystem-backed cache for generation results."""
from __future__ import annotations

import json
from dataclasses import dataclass
from hashlib import sha1
from pathlib import Path
from typing import Dict, Optional

from ..config import Settings


@dataclass
class ArtifactBundle:
    """Reference to previously generated artifacts."""

    job_id: str
    mix_wav: Path
    mix_mp3: Path
    stems: Dict[str, Path]
    lufs: float
    seed: int


_CACHE_DIRNAME = "_cache"
_METADATA_FILENAME = "metadata.json"


def _cache_dir(settings: Settings) -> Path:
    path = settings.artifacts_dir / _CACHE_DIRNAME
    path.mkdir(exist_ok=True)
    return path


def _index_path(settings: Settings) -> Path:
    return _cache_dir(settings) / "index.json"


def _load_index(settings: Settings) -> Dict[str, str]:
    path = _index_path(settings)
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def _write_index(settings: Settings, data: Dict[str, str]) -> None:
    path = _index_path(settings)
    path.write_text(json.dumps(data, indent=2))


def _key_digest(key: Dict[str, object]) -> str:
    serialized = json.dumps(key, sort_keys=True)
    return sha1(serialized.encode("utf-8")).hexdigest()


def get_or_none(key: Dict[str, object], settings: Settings) -> Optional[ArtifactBundle]:
    index = _load_index(settings)
    digest = _key_digest(key)
    job_id = index.get(digest)
    if not job_id:
        return None
    job_dir = settings.artifacts_dir / job_id
    metadata_path = job_dir / _METADATA_FILENAME
    if not metadata_path.exists():
        return None
    metadata = json.loads(metadata_path.read_text())
    stems_dir = job_dir / "stems"
    stems = {stem.stem: stem for stem in stems_dir.glob("*.wav")}
    return ArtifactBundle(
        job_id=job_id,
        mix_wav=job_dir / "mix.wav",
        mix_mp3=job_dir / "mix.mp3",
        stems=stems,
        lufs=metadata.get("lufs", -14.0),
        seed=metadata.get("seed", 0),
    )


def store(key: Dict[str, object], bundle: ArtifactBundle, settings: Settings) -> None:
    index = _load_index(settings)
    digest = _key_digest(key)
    index[digest] = bundle.job_id
    _write_index(settings, index)
    metadata_path = (settings.artifacts_dir / bundle.job_id) / _METADATA_FILENAME
    metadata_path.write_text(json.dumps({"lufs": bundle.lufs, "seed": bundle.seed}, indent=2))

