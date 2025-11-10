"""Lightweight MusicGen wrapper used for local development and tests."""
from __future__ import annotations

import math
import tempfile
from pathlib import Path
from random import Random
from typing import Optional

from ..utils.audio import SAMPLE_RATE, apply_fade, mix, noise, read_wav, sine_wave, write_wav


def generate_bed(
    prompt: str,
    bpm: int,
    key: str,
    duration: int,
    seed: int,
    melody_ref: Optional[Path] = None,
) -> Path:
    """Produce a deterministic mock audio bed using sine components."""

    rng = Random(seed)
    base_note = rng.randint(0, 5)
    base_freq = 110 * (2 ** (base_note / 12))
    harmonics = [sine_wave(base_freq, duration, 0.6)]
    harmonics.append(sine_wave(base_freq * 2, duration, 0.3))
    harmonics.append(sine_wave(base_freq * 0.5, duration, 0.2))

    bed = mix(harmonics)

    if melody_ref is not None and melody_ref.exists():
        melody_data = read_wav(melody_ref)
        # pad or trim to duration
        expected_len = int(SAMPLE_RATE * duration)
        if len(melody_data) < expected_len:
            melody_data = melody_data + [0.0] * (expected_len - len(melody_data))
        else:
            melody_data = melody_data[:expected_len]
        bed = [b + 0.2 * m for b, m in zip(bed, melody_data)]

    groove = noise(duration, 0.08, seed + 101)
    bed = [b + g for b, g in zip(bed, groove)]

    bed = apply_fade(bed)
    peak = max((abs(sample) for sample in bed), default=1.0)
    bed = [sample / peak * 0.6 for sample in bed]

    tmp = tempfile.NamedTemporaryFile(suffix="_bed.wav", delete=False)
    write_wav(Path(tmp.name), bed)
    return Path(tmp.name)

