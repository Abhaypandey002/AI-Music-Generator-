"""Lightweight FastAPI-compatible shim for local testing."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Iterable, List, Optional


class HTTPException(Exception):
    def __init__(self, status_code: int, detail: str | None = None) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail or ""


@dataclass
class Route:
    path: str
    methods: Iterable[str]
    endpoint: Callable[..., Any]


class FastAPI:
    def __init__(self, title: str = "", version: str = "") -> None:
        self.title = title
        self.version = version
        self.routes: List[Route] = []
        self.middlewares: List[Any] = []
        self.mounts: List[tuple[str, Any, Optional[str]]] = []

    def add_api_route(self, path: str, endpoint: Callable[..., Any], methods: Iterable[str]) -> None:
        self.routes.append(Route(path, [m.upper() for m in methods], endpoint))

    def post(self, path: str, **_kwargs: Any) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            self.add_api_route(path, func, ["POST"])
            return func

        return decorator

    def get(self, path: str, **_kwargs: Any) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            self.add_api_route(path, func, ["GET"])
            return func

        return decorator

    def add_middleware(self, middleware_cls: type, **options: Any) -> None:
        self.middlewares.append((middleware_cls, options))

    def mount(self, path: str, app: Any, name: Optional[str] = None) -> None:
        self.mounts.append((path.rstrip("/"), app, name))


class status:
    HTTP_200_OK = 200
    HTTP_202_ACCEPTED = 202


__all__ = ["FastAPI", "HTTPException", "status"]
