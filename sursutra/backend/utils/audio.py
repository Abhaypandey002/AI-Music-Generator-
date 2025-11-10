"""Pure Python audio helpers to avoid heavyweight dependencies."""
from __future__ import annotations

import math
import wave
from array import array
from random import Random
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

SAMPLE_RATE = 44_100


def sine_wave(freq: float, duration: float, amplitude: float = 1.0) -> List[float]:
    samples = int(SAMPLE_RATE * duration)
    return [amplitude * math.sin(2 * math.pi * freq * t / SAMPLE_RATE) for t in range(samples)]


def noise(duration: float, amplitude: float, seed: int) -> List[float]:
    rng = Random(seed)
    samples = int(SAMPLE_RATE * duration)
    return [amplitude * (rng.random() * 2 - 1) for _ in range(samples)]


def mix(signals: Sequence[Sequence[float]]) -> List[float]:
    length = max((len(sig) for sig in signals), default=0)
    mixdown = [0.0] * length
    for sig in signals:
        for idx, value in enumerate(sig):
            mixdown[idx] += value
    return mixdown


def pad(signal: Sequence[float], length: int) -> List[float]:
    if len(signal) >= length:
        return list(signal[:length])
    return list(signal) + [0.0] * (length - len(signal))


def apply_fade(signal: Sequence[float]) -> List[float]:
    total = len(signal)
    if total == 0:
        return []
    fade_len = max(1, total // 200)
    result = list(signal)
    for i in range(fade_len):
        result[i] *= i / fade_len
        result[-i - 1] *= i / fade_len
    return result


def rms(signal: Sequence[float]) -> float:
    if not signal:
        return 0.0
    return math.sqrt(sum(sample * sample for sample in signal) / len(signal))


def apply_gain(signal: Sequence[float], gain_db: float) -> List[float]:
    factor = 10 ** (gain_db / 20)
    return [sample * factor for sample in signal]


def peak(signal: Sequence[float]) -> float:
    return max((abs(sample) for sample in signal), default=0.0)


def limit(signal: Sequence[float], ceiling_dbfs: float) -> List[float]:
    ceiling = 10 ** (ceiling_dbfs / 20)
    return [max(-ceiling, min(ceiling, sample)) for sample in signal]


def write_wav(path: Path, signal: Sequence[float]) -> None:
    pcm = array("h")
    for sample in signal:
        value = max(-1.0, min(1.0, sample))
        pcm.append(int(value * 32767))
    with wave.open(str(path), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(pcm.tobytes())


def read_wav(path: Path) -> List[float]:
    with wave.open(str(path), "rb") as wav_file:
        frames = wav_file.readframes(wav_file.getnframes())
    pcm = array("h")
    pcm.frombytes(frames)
    return [sample / 32767 for sample in pcm]


def to_bytes(signal: Sequence[float]) -> bytes:
    pcm = array("h")
    for sample in signal:
        value = max(-1.0, min(1.0, sample))
        pcm.append(int(value * 32767))
    return pcm.tobytes()

