"""Stub CORS middleware."""
from __future__ import annotations


class CORSMiddleware:  # pragma: no cover - behaviour is not simulated
    def __init__(self, app, **_options):
        self.app = app

