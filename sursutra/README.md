# SurSutra — Hindi AI Music Generator (Instrumentals)

SurSutra lets you create Hindi-flavoured instrumental beds with style presets, BPM/key/duration control, deterministic seeds, and downloadable WAV/MP3 renders plus stems.

## Features

- Style presets: Hip-Hop, Lofi/Slow, Romantic Ballad, Festival Upbeat
- Toggle Indian instruments and optional drums/SFX layers
- Deterministic seeds for reproducible generations
- Downloadable stereo mix (WAV/MP3) and four stems (drums, bass, lead, pad)
- Optional melody conditioning via base64-encoded audio snippet

## Prerequisites

- Python 3.10+
- Node 18+
- (Optional) NVIDIA GPU with CUDA 11+ for faster inference
- FFmpeg available on your `PATH` (`ffmpeg -version`)

## Setup

```bash
git clone <this repo>
cd sursutra

# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env    # edit as needed

# Frontend
cd ../frontend
npm install
```

## Environment (.env.example)

```ini
# Backend
PORT=8000
ARTIFACTS_DIR=../artifacts
ENABLE_STABLE_AUDIO=false
ENABLE_DDSP=true
MUSICGEN_CHECKPOINT=facebook/musicgen-small   # can be local path
DEVICE=auto   # auto|cpu|cuda
MAX_DURATION_SEC=120
POST_CHAIN_CEILING_DBFS=-0.8
```

## Run (two terminals)

```bash
# Terminal 1 - backend
cd backend && source .venv/bin/activate
uvicorn app:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2 - frontend
cd frontend
npm run dev
```

Visit: http://localhost:5173

## API Usage

```bash
curl -X POST http://localhost:8000/generate \
  -H 'Content-Type: application/json' \
  -d '{
    "style":"hiphop",
    "mood":"moody",
    "bpm":88,
    "key":"A minor",
    "duration_sec":60,
    "seed":1337,
    "use_indian_instruments":true,
    "enable_drums_sfx":false
  }'

# Poll
curl http://localhost:8000/jobs/<job_id>
```

## Model Weights

By default the backend references Hugging Face identifiers. Override `MUSICGEN_CHECKPOINT` with a local path for offline mode. See [MODEL_LICENSES.md](MODEL_LICENSES.md) for licence details.

## Troubleshooting

- If audio is too short: raise `MAX_DURATION_SEC` or disable optional layers.
- CPU fallback: reduce `duration_sec` or pick a smaller checkpoint.
- If clipping: adjust `POST_CHAIN_CEILING_DBFS` in settings.

## Testing

Run unit tests from `backend/`:

```bash
pytest
```

## Docker

```bash
docker-compose up --build
```

This launches the FastAPI backend on port 8000 and the Vite frontend on port 5173. Artifacts persist to the `artifacts/` directory on the host.
