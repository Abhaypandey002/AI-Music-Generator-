"""DDSP-inspired placeholder synthesiser for Indian lead instruments."""
from __future__ import annotations

import tempfile
from pathlib import Path
from random import Random
from typing import Iterable

from ..utils.audio import SAMPLE_RATE, sine_wave, write_wav


def render_lead_midi(bpm: int, key: str, duration: int, seed: int) -> Path:
    """Create a deterministic pseudo-MIDI description."""

    rng = Random(seed + 33)
    steps = int(duration * bpm / 60)
    notes = [str(60 + rng.randint(-5, 5)) for _ in range(max(1, steps))]
    tmp = tempfile.NamedTemporaryFile(suffix="_lead.txt", delete=False)
    tmp.write(" ".join(notes).encode("utf-8"))
    tmp.flush()
    return Path(tmp.name)


def synthesise_lead(midi_path: Path, duration: int, seed: int) -> Path:
    """Turn the pseudo-MIDI data into a sine-based audio lead."""

    if not midi_path.exists():  # pragma: no cover - defensive
        raise FileNotFoundError(midi_path)

    data = midi_path.read_text().strip().split()
    notes = [int(n) for n in data if n.isdigit()]
    if not notes:
        notes = [60]

    total_samples = int(SAMPLE_RATE * duration)
    audio = [0.0] * total_samples

    for idx, note in enumerate(notes):
        freq = 440.0 * (2 ** ((note - 69) / 12))
        layer = sine_wave(freq, duration, amplitude=0.1)
        for i in range(total_samples):
            audio[i] += layer[i]

    peak = max((abs(sample) for sample in audio), default=1.0)
    audio = [sample / peak for sample in audio]
    tmp = tempfile.NamedTemporaryFile(suffix="_lead.wav", delete=False)
    write_wav(Path(tmp.name), audio)
    return Path(tmp.name)


# Backwards compatibility spelling
synthesize_lead = synthesise_lead

