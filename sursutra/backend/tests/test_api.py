import time

from ..fastapi.testclient import TestClient

from ..app import app

client = TestClient(app)


def test_healthz():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["ok"] is True


def test_generate_job_flow():
    payload = {
        "style": "hiphop",
        "mood": "moody",
        "bpm": 88,
        "key": "A minor",
        "duration_sec": 2,
        "seed": 99,
        "use_indian_instruments": False,
        "enable_drums_sfx": False,
    }

    resp = client.post("/generate", json=payload)
    assert resp.status_code == 202
    job_id = resp.json()["job_id"]

    for _ in range(40):
        poll = client.get(f"/jobs/{job_id}")
        assert poll.status_code == 200
        body = poll.json()
        if body["status"] == "done":
            result = body["result"]
            break
        time.sleep(0.1)
    else:  # pragma: no cover - would fail test if job does not complete
        raise AssertionError("job did not finish")

    assert "mix_wav_url" in result
    wav_resp = client.get(result["mix_wav_url"])
    assert wav_resp.status_code == 200
    assert set(result["stems"].keys()) == {"drums", "bass", "lead", "pad"}

