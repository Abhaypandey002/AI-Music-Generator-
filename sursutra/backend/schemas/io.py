"""I/O schemas for the SurSutra backend API."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, Optional


class StyleEnum(str, Enum):
    """Supported musical style presets."""

    HIPHOP = "hiphop"
    LOFI = "lofi"
    BALLAD = "ballad"
    FESTIVAL = "festival"


@dataclass
class GenerationRequest:
    """Payload accepted by the ``/generate`` endpoint."""

    style: StyleEnum
    mood: str
    bpm: int
    key: str
    duration_sec: int
    seed: Optional[int] = None
    use_indian_instruments: bool = True
    enable_drums_sfx: bool = False
    melody_ref_base64: Optional[str] = None

    def __post_init__(self) -> None:
        self.mood = self.mood.strip()
        self.key = self.key.strip()
        if len(self.mood) < 2:
            raise ValueError("mood too short")
        if self.bpm <= 0:
            raise ValueError("bpm must be positive")
        if self.duration_sec <= 0:
            raise ValueError("duration must be positive")
        if self.seed is not None and (self.seed < 0 or self.seed > 2**32 - 1):
            raise ValueError("seed out of range")

    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "GenerationRequest":
        payload = dict(data)
        payload["style"] = StyleEnum(payload["style"])
        return cls(**payload)  # type: ignore[arg-type]

    def to_dict(self) -> Dict[str, object]:
        return {
            "style": self.style.value,
            "mood": self.mood,
            "bpm": self.bpm,
            "key": self.key,
            "duration_sec": self.duration_sec,
            "seed": self.seed,
            "use_indian_instruments": self.use_indian_instruments,
            "enable_drums_sfx": self.enable_drums_sfx,
            "melody_ref_base64": self.melody_ref_base64,
        }


class JobStatus(str, Enum):
    """Enumeration of job lifecycle stages."""

    QUEUED = "queued"
    RUNNING = "running"
    DONE = "done"
    ERROR = "error"


@dataclass
class GenerationResult:
    """Artifacts exposed after a successful generation."""

    mix_wav_url: str
    mix_mp3_url: str
    stems: Dict[str, str]
    seed: int
    lufs: float

    def to_dict(self) -> Dict[str, object]:
        return {
            "mix_wav_url": self.mix_wav_url,
            "mix_mp3_url": self.mix_mp3_url,
            "stems": self.stems,
            "seed": self.seed,
            "lufs": self.lufs,
        }


@dataclass
class GenerationJobResponse:
    """Schema returned by the job polling endpoint."""

    job_id: str
    status: JobStatus
    result: Optional[GenerationResult] = None
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, object]:
        return {
            "job_id": self.job_id,
            "status": self.status.value,
            "result": self.result.to_dict() if self.result else None,
            "error": self.error,
        }


@dataclass
class GenerateResponse:
    """Schema returned immediately after queueing a job."""

    job_id: str
    status: JobStatus = JobStatus.QUEUED

    def to_dict(self) -> Dict[str, object]:
        return {"job_id": self.job_id, "status": self.status.value}

