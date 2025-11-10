from ..generation.router import route_request
from ..schemas.io import GenerationRequest, StyleEnum


def build_request(style: StyleEnum) -> GenerationRequest:
    return GenerationRequest(
        style=style,
        mood="moody",
        bpm=90,
        key="A minor",
        duration_sec=30,
        seed=123,
        use_indian_instruments=True,
        enable_drums_sfx=False,
    )


def test_route_request_adds_tags():
    payload = build_request(StyleEnum.HIPHOP)
    prompt = route_request(payload)
    assert "tabla-inspired" in prompt.text
    assert prompt.bpm <= 92
    assert prompt.seed == 123


def test_route_request_infers_seed_when_missing():
    payload = build_request(StyleEnum.LOFI)
    payload.seed = None
    prompt = route_request(payload)
    assert prompt.seed is not None


def test_key_bias_applied():
    payload = build_request(StyleEnum.BALLAD)
    payload.key = "C"
    prompt = route_request(payload)
    assert "major" in prompt.key

