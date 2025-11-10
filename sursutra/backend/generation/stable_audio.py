"""Optional Stable Audio Open layer stub."""
from __future__ import annotations

import tempfile
from pathlib import Path
from random import Random

from ..utils.audio import SAMPLE_RATE, noise, write_wav


def generate_drums_sfx(bpm: int, duration: int, seed: int) -> Path:
    """Create a deterministic percussive texture as a placeholder."""

    rng = Random(seed + 17)
    base = noise(duration, 0.25, seed + 42)
    pulses = int(SAMPLE_RATE * 60 / max(bpm, 1))
    for idx in range(0, len(base), max(1, pulses)):
        base[idx] += 0.5
    base = [max(-1.0, min(1.0, sample)) for sample in base]

    tmp = tempfile.NamedTemporaryFile(suffix="_stable.wav", delete=False)
    write_wav(Path(tmp.name), base)
    return Path(tmp.name)

