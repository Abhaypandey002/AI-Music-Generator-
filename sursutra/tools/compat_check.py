#!/usr/bin/env python3
"""Compatibility checks for SurSutra."""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

REQUIRED_IMPORTS = ["fastapi", "torch", "pyloudnorm"]
REQUIRED_PATHS = [
    Path("backend/app.py"),
    Path("backend/config/settings.py"),
    Path("backend/schemas/io.py"),
    Path("frontend/src/App.tsx"),
    Path("docker-compose.yml"),
]


def ensure_imports() -> None:
    for module in REQUIRED_IMPORTS:
        try:
            importlib.import_module(module)
        except Exception as exc:  # pragma: no cover - diagnostics only
            raise SystemExit(f"failed to import {module}: {exc}")


def ensure_paths(base: Path) -> None:
    missing = [str(path) for path in REQUIRED_PATHS if not (base / path).exists()]
    if missing:
        raise SystemExit(f"missing required files: {', '.join(missing)}")


def ensure_endpoints() -> None:
    from sursutra.backend.app import app

    paths = {route.path for route in app.routes}
    for required in {"/generate", "/jobs/{job_id}", "/healthz"}:
        if required not in paths:
            raise SystemExit(f"missing endpoint {required}")


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(repo_root / "backend"))
    sys.path.insert(0, str(repo_root))
    sys.path.insert(0, str(repo_root.parent))
    ensure_paths(repo_root)
    ensure_imports()
    ensure_endpoints()
    print("compatibility check passed")


if __name__ == "__main__":
    main()
