"""FastAPI application for the SurSutra backend."""
from __future__ import annotations

import asyncio
import base64
import tempfile
import uuid
from pathlib import Path
from typing import Dict, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .audio_post.post_chain import mix_and_master
from .cache import fs_cache
from .config import get_settings
from .generation import router as style_router
from .generation import ddsp_synth, musicgen, stable_audio
from .schemas import (
    GenerateResponse,
    GenerationJobResponse,
    GenerationRequest,
    GenerationResult,
    JobStatus,
)
from .storage.local_store import LocalStore
from .telemetry.logging import get_logger

settings = get_settings()
logger = get_logger()

app = FastAPI(title="SurSutra Backend", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/artifacts", StaticFiles(directory=settings.artifacts_dir), name="artifacts")

store = LocalStore(settings.artifacts_dir)


class JobState:
    def __init__(self) -> None:
        self.status: JobStatus = JobStatus.QUEUED
        self.result: Optional[GenerationResult] = None
        self.error: Optional[str] = None


_jobs: Dict[str, JobState] = {}
_jobs_lock = asyncio.Lock()


async def _update_job(job_id: str, *, status: Optional[JobStatus] = None, result: Optional[GenerationResult] = None, error: Optional[str] = None) -> None:
    async with _jobs_lock:
        job = _jobs[job_id]
        if status is not None:
            job.status = status
        if result is not None:
            job.result = result
        if error is not None:
            job.error = error


async def _process_job(job_id: str, payload: GenerationRequest, melody_path: Optional[Path]) -> None:
    await _update_job(job_id, status=JobStatus.RUNNING)
    cache_key = {
        "style": payload.style.value,
        "mood": payload.mood,
        "bpm": payload.bpm,
        "key": payload.key,
        "duration": payload.duration_sec,
        "seed": payload.seed,
        "use_indian_instruments": payload.use_indian_instruments,
        "enable_drums_sfx": payload.enable_drums_sfx,
    }
    try:
        prompt = style_router.route_request(payload)

        bed_path = musicgen.generate_bed(
            prompt.text,
            prompt.bpm,
            prompt.key,
            prompt.duration,
            prompt.seed,
            melody_path,
        )

        layers: list[Path] = []
        if payload.enable_drums_sfx and settings.enable_stable_audio:
            layers.append(stable_audio.generate_drums_sfx(prompt.bpm, prompt.duration, prompt.seed))
        if payload.use_indian_instruments and settings.enable_ddsp:
            midi_path = ddsp_synth.render_lead_midi(prompt.bpm, prompt.key, prompt.duration, prompt.seed)
            layers.append(ddsp_synth.synthesize_lead(midi_path, prompt.duration, prompt.seed))

        job_dir = store.prepare_job_dir(job_id)
        mix_wav, mix_mp3, stems_dir, stems_paths, lufs = mix_and_master(bed_path, layers, job_dir, settings)

        result = GenerationResult(
            mix_wav_url=store.to_url(mix_wav),
            mix_mp3_url=store.to_url(mix_mp3),
            stems={stem: store.to_url(path) for stem, path in stems_paths.items()},
            seed=prompt.seed,
            lufs=lufs,
        )

        await _update_job(job_id, status=JobStatus.DONE, result=result)

        bundle = fs_cache.ArtifactBundle(
            job_id=job_id,
            mix_wav=mix_wav,
            mix_mp3=mix_mp3,
            stems=stems_paths,
            lufs=lufs,
            seed=prompt.seed,
        )
        fs_cache.store(cache_key, bundle, settings)
    except Exception as exc:  # pragma: no cover - defensive
        logger.exception("Job %s failed", job_id)
        await _update_job(job_id, status=JobStatus.ERROR, error=str(exc))
    finally:
        if melody_path and melody_path.exists():
            melody_path.unlink(missing_ok=True)


@app.post("/generate", response_model=GenerateResponse, status_code=202)
async def generate(payload: GenerationRequest) -> GenerateResponse:
    job_id = str(uuid.uuid4())
    async with _jobs_lock:
        _jobs[job_id] = JobState()

    if payload.duration_sec > settings.max_duration_sec:
        raise HTTPException(status_code=400, detail="duration exceeds maximum allowed")

    melody_path: Optional[Path] = None
    if payload.melody_ref_base64:
        data = base64.b64decode(payload.melody_ref_base64)
        tmp = tempfile.NamedTemporaryFile(suffix="_melody.wav", delete=False)
        tmp.write(data)
        tmp.flush()
        melody_path = Path(tmp.name)

    asyncio.create_task(_process_job(job_id, payload, melody_path))
    return GenerateResponse(job_id=job_id)


@app.get("/jobs/{job_id}", response_model=GenerationJobResponse)
async def get_job(job_id: str) -> GenerationJobResponse:
    async with _jobs_lock:
        job = _jobs.get(job_id)
        if job is None:
            raise HTTPException(status_code=404, detail="job not found")
        return GenerationJobResponse(job_id=job_id, status=job.status, result=job.result, error=job.error)


@app.get("/healthz")
async def healthz() -> Dict[str, bool]:
    return {"ok": True}

