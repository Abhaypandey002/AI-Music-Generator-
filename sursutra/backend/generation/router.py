"""Style routing utilities."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

from ..schemas.io import GenerationRequest, StyleEnum


@dataclass
class PromptTemplate:
    """Resolved prompt parameters for a generation request."""

    text: str
    bpm: int
    key: str
    duration: int
    seed: int


_STYLE_CONFIG: Dict[StyleEnum, Dict[str, object]] = {
    StyleEnum.HIPHOP: {
        "bpm_range": (80, 92),
        "key_bias": "minor",
        "tags": "tabla-inspired percussion optional, warm 808, swung groove, vinyl texture",
        "base_prompt": "Hindi instrumental hip-hop, moody vibe, swung groove, optional tabla-inspired percussion, warm 808, sparse pads, clean low end, no vocals.",
    },
    StyleEnum.LOFI: {
        "bpm_range": (60, 78),
        "key_bias": "maj7",
        "tags": "soft drums, dusty tape, gentle tanpura drone, spacious reverb, chill",
        "base_prompt": "Hindi lofi instrumental, chilled and nostalgic, gentle tanpura drone, soft drums, dusty tape texture, lush reverb, no vocals.",
    },
    StyleEnum.BALLAD: {
        "bpm_range": (65, 78),
        "key_bias": "major",
        "tags": "romantic strings, bansuri lead phrases, light piano arpeggios",
        "base_prompt": "Romantic Hindi instrumental ballad, expressive strings, lyrical bansuri lead phrases, delicate piano arpeggios, cinematic warmth, no vocals.",
    },
    StyleEnum.FESTIVAL: {
        "bpm_range": (100, 116),
        "key_bias": "major",
        "tags": "energetic dhol-style patterns, bright pads, catchy plucks",
        "base_prompt": "Energetic Hindi festival instrumental, bright plucks, dhol-style percussion patterns, uplifting pads, crowd-ready, no vocals.",
    },
}


def _clamp_bpm(bpm: int, bpm_range: Tuple[int, int]) -> int:
    lower, upper = bpm_range
    return max(lower, min(upper, bpm))


def _apply_key_bias(key: str, bias: str) -> str:
    normalized = key.lower()
    if bias == "maj7" and "maj7" not in normalized:
        return f"{key.split()[0]} maj7"
    if bias in normalized:
        return key
    if bias in {"major", "minor"} and bias not in normalized:
        base = key.split()[0]
        return f"{base} {bias}"
    return key


def route_request(payload: GenerationRequest) -> PromptTemplate:
    """Produce a prompt template for the incoming request."""

    config = _STYLE_CONFIG[payload.style]
    bpm_range = config["bpm_range"]  # type: ignore[assignment]
    key_bias = config["key_bias"]  # type: ignore[assignment]
    tags = config["tags"]  # type: ignore[assignment]

    bpm = _clamp_bpm(payload.bpm, bpm_range)
    key = _apply_key_bias(payload.key, key_bias)
    seed = payload.seed if payload.seed is not None else abs(hash((payload.style, payload.mood, payload.bpm, payload.key))) % (2**32)

    instrumentation = "bansuri, sitar, tanpura" if payload.use_indian_instruments else "synth, pads"

    mood_phrase = f"{payload.mood.strip()}, {tags}"
    text = (
        f"Hindi instrumental {payload.style.value} track, {mood_phrase}. "
        f"Instrumentation: {instrumentation}; arrangement with intro/verse/chorus; "
        f"clean low-end; no vocals."
    )

    return PromptTemplate(text=text, bpm=bpm, key=key, duration=payload.duration_sec, seed=seed)

