from pathlib import Path

import os

from ..audio_post.post_chain import mix_and_master
from ..config import Settings
from ..utils import audio


def _write_sine(path: Path, freq: float, duration: int) -> None:
    samples = audio.sine_wave(freq, duration, amplitude=0.2)
    audio.write_wav(path, samples)


def test_mix_and_master_produces_outputs(tmp_path: Path):
    bed_path = tmp_path / "bed.wav"
    layer_path = tmp_path / "layer.wav"
    _write_sine(bed_path, 220, 2)
    _write_sine(layer_path, 440, 2)

    os.environ["ARTIFACTS_DIR"] = str(tmp_path / "artifacts")
    settings = Settings.load()
    job_dir = settings.artifacts_dir / "test"
    job_dir.mkdir(parents=True, exist_ok=True)

    mix_wav, mix_mp3, stems_dir, stems_paths, lufs = mix_and_master(bed_path, [layer_path], job_dir, settings)

    assert mix_wav.exists()
    assert mix_mp3.exists()
    assert stems_dir.exists()
    assert set(stems_paths.keys()) == {"drums", "bass", "lead", "pad"}
    assert abs(lufs - (-14.0)) < 2.0

