"""Simplified TestClient compatible with the shim FastAPI implementation."""
from __future__ import annotations

import asyncio
import inspect
import json
import threading
from dataclasses import dataclass, is_dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, Optional


@dataclass
class Response:
    status_code: int
    _body: Any

    def __post_init__(self) -> None:
        if isinstance(self._body, (dict, list)):
            self._json = self._body
            self._content = json.dumps(self._body).encode("utf-8")
        elif isinstance(self._body, bytes):
            self._json = None
            self._content = self._body
        else:
            text = str(self._body)
            self._json = None
            self._content = text.encode("utf-8")

    def json(self) -> Any:
        if self._json is not None:
            return self._json
        return json.loads(self._content.decode("utf-8"))

    def text(self) -> str:
        return self._content.decode("utf-8")

    @property
    def content(self) -> bytes:
        return self._content


class TestClient:
    def __init__(self, app: Any) -> None:
        self.app = app
        self.loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self.loop.run_forever, daemon=True)
        self._thread.start()

    def _run(self, coroutine: asyncio.Future) -> Any:
        future = asyncio.run_coroutine_threadsafe(coroutine, self.loop)
        return future.result()

    def _match_route(self, method: str, path: str) -> tuple[Callable[..., Any], Dict[str, str]]:
        for mount_path, mount_app, _ in getattr(self.app, "mounts", []):
            if path.startswith(mount_path + "/"):
                relative = path[len(mount_path) + 1 :]
                file_path = Path(getattr(mount_app, "directory")) / relative
                if file_path.exists():
                    return (lambda: Response(200, file_path.read_bytes())), {}
                return (lambda: Response(404, "Not Found")), {}

        for route in self.app.routes:
            if method.upper() not in route.methods:
                continue
            params = self._extract_params(route.path, path)
            if params is not None:
                return route.endpoint, params
        raise LookupError(f"route not found for {method} {path}")

    @staticmethod
    def _extract_params(pattern: str, path: str) -> Optional[Dict[str, str]]:
        pattern_parts = [part for part in pattern.strip("/").split("/") if part]
        path_parts = [part for part in path.strip("/").split("/") if part]
        if len(pattern_parts) != len(path_parts):
            return None
        params: Dict[str, str] = {}
        for pattern_part, path_part in zip(pattern_parts, path_parts):
            if pattern_part.startswith("{") and pattern_part.endswith("}"):
                params[pattern_part[1:-1]] = path_part
            elif pattern_part != path_part:
                return None
        return params

    def _prepare_kwargs(self, endpoint: Callable[..., Any], params: Dict[str, str], body: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        signature = inspect.signature(endpoint)
        kwargs: Dict[str, Any] = {}
        for name, parameter in signature.parameters.items():
            if name in params:
                kwargs[name] = params[name]
                continue
            if body is not None and not kwargs:
                annotation = parameter.annotation
                if isinstance(annotation, str):
                    annotation = endpoint.__globals__.get(annotation, annotation)
                if hasattr(annotation, "from_dict"):
                    kwargs[name] = annotation.from_dict(body)  # type: ignore[arg-type]
                elif hasattr(annotation, "model_validate"):
                    kwargs[name] = annotation.model_validate(body)  # type: ignore[attr-defined]
                else:
                    kwargs[name] = body
                body = None
            else:
                kwargs[name] = None
        return kwargs

    def request(self, method: str, path: str, json_body: Optional[Dict[str, Any]] = None) -> Response:
        try:
            endpoint, params = self._match_route(method, path)
        except LookupError:
            return Response(404, "Not Found")

        kwargs = self._prepare_kwargs(endpoint, params, json_body)
        try:
            result = endpoint(**kwargs)
            if isinstance(result, Response):
                return result
            if inspect.iscoroutine(result):
                result = self._run(result)  # type: ignore[arg-type]
            if isinstance(result, Response):
                return result
            if hasattr(result, "to_dict"):
                result = result.to_dict()
            elif hasattr(result, "model_dump"):
                result = result.model_dump()
            elif is_dataclass(result):
                result = result.__dict__
            return Response(200 if method.upper() == "GET" else 202, result)
        except Exception as exc:
            if getattr(exc, "status_code", None):
                detail = getattr(exc, "detail", "")
                return Response(exc.status_code, {"detail": detail})
            raise

    def get(self, path: str) -> Response:
        return self.request("GET", path)

    def post(self, path: str, json: Optional[Dict[str, Any]] = None) -> Response:
        return self.request("POST", path, json)

    def close(self) -> None:
        self.loop.call_soon_threadsafe(self.loop.stop)
        self._thread.join(timeout=1)

    def __del__(self) -> None:  # pragma: no cover - cleanup
        try:
            self.close()
        except Exception:
            pass

