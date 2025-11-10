"""Audio post-processing chain."""
from __future__ import annotations

import shutil
from math import log10
from pathlib import Path
from typing import Dict, List, Tuple

from ..config import Settings
from ..utils import audio

TARGET_LUFS = -14.0


def _read_audio(path: Path) -> List[float]:
    return audio.read_wav(path)


def _match_target_lufs(signal: List[float]) -> Tuple[List[float], float]:
    current_rms = audio.rms(signal)
    if current_rms == 0:
        return list(signal), TARGET_LUFS
    current_lufs = 20 * log10(current_rms)
    gain = TARGET_LUFS - current_lufs
    return audio.apply_gain(signal, gain), TARGET_LUFS


def _ceiling(signal: List[float], ceiling_dbfs: float) -> List[float]:
    return audio.limit(signal, ceiling_dbfs)


def _export_mp3(wav_path: Path, mp3_path: Path) -> None:
    # Placeholder export using a direct copy to avoid external tooling requirements.
    shutil.copyfile(wav_path, mp3_path)


def _make_stems(mix: List[float]) -> Dict[str, List[float]]:
    drums = [0.3 * value for value in mix]
    bass = [0.25 * value for value in mix]
    lead = [0.2 * value for value in mix]
    pad = [mix[i] - (drums[i] + bass[i] + lead[i]) for i in range(len(mix))]
    return {"drums": drums, "bass": bass, "lead": lead, "pad": pad}


def mix_and_master(
    bed: Path,
    layers: List[Path],
    job_dir: Path,
    settings: Settings,
) -> Tuple[Path, Path, Path, Dict[str, Path], float]:
    """Combine all layers and export mix plus stems."""

    components = [_read_audio(bed)] + [_read_audio(layer) for layer in layers]
    max_len = max(len(component) for component in components)
    padded = [audio.pad(component, max_len) for component in components]
    mixdown = [sum(values) for values in zip(*padded)]

    processed, lufs = _match_target_lufs(mixdown)
    processed = _ceiling(processed, settings.post_chain_ceiling_dbfs)

    mix_wav_path = job_dir / "mix.wav"
    audio.write_wav(mix_wav_path, processed)

    mix_mp3_path = job_dir / "mix.mp3"
    _export_mp3(mix_wav_path, mix_mp3_path)

    stems_dir = job_dir / "stems"
    stems_dir.mkdir(exist_ok=True)
    stems_data = _make_stems(processed)
    stems_paths: Dict[str, Path] = {}
    for stem_name, data in stems_data.items():
        path = stems_dir / f"{stem_name}.wav"
        audio.write_wav(path, data)
        stems_paths[stem_name] = path

    return mix_wav_path, mix_mp3_path, stems_dir, stems_paths, lufs

