"""Request-input policy for the FastAPI server (refactor A6, ``server.py`` move 1).

Identifier and operator-seat charsets, the non-finite and boolean-as-number body check (IP-1082),
and the vignette-load error mapping (IP-1310). Moved verbatim from ``server.py``; it imports
nothing from ``spacesim.ui_web``.
"""

from __future__ import annotations

import json
import math
import re
from contextlib import contextmanager
from typing import Any

from fastapi import HTTPException, Request

# Audit Jun 2026 §D2 — server-side validation for client-supplied identifiers
# that flow into rendered DOM, eventlog payloads, and the YAML loader.
_ID_RE = re.compile(r"^[A-Za-z0-9_.\-]{1,64}$")


def _validate_id(value: str, *, field: str) -> str:
    if not isinstance(value, str) or not _ID_RE.match(value):
        raise ValueError(f"{field} must match {_ID_RE.pattern}")
    return value


_SEAT_RE = re.compile(r"^[A-Za-z0-9_. -]{0,64}$")


def _validate_seat(value: str | None, *, field: str) -> str | None:
    """IP-1160 — operator-seat names: letters, digits, ``-``, ``_``, ``.`` and space; at most 64."""
    if value is not None and not _SEAT_RE.match(value):
        raise ValueError(f"{field} must match {_SEAT_RE.pattern}")
    return value


def _first_nonfinite(value: Any, path: str = "body") -> str | None:
    """IP-1082 (NFR-1600, FR-4330) — the path of the first ``NaN``/``Infinity``/``-Infinity`` number
    anywhere in a decoded JSON value (nested lists/objects included), else None. Starlette's JSON
    parser accepts those literals, so a pydantic ``float``/``int`` field would otherwise admit them."""
    if isinstance(value, float):
        return None if math.isfinite(value) else path
    if isinstance(value, dict):
        for k, v in value.items():
            hit = _first_nonfinite(v, f"{path}.{k}")
            if hit:
                return hit
    elif isinstance(value, list):
        for i, v in enumerate(value):
            hit = _first_nonfinite(v, f"{path}[{i}]")
            if hit:
                return hit
    return None


# Fields that must be JSON numbers: pydantic would coerce ``true`` to 1.0 / 1 (IP-1082, review F4).
_NUMBER_ONLY = {
    "/clock": ("rate",), "/step": ("dt_sim_s",), "/advance": ("t",), "/rewind": ("t",), "/undo": ("n",),
    "/aar/playback/start": ("speed",), "/aar/playback/advance": ("dt_s",), "/aar/playback/speed": ("speed",),
    "/inject": ("at_sim_t",), "/edit": ("at_sim_t",),      # IP-1084 — a boolean would coerce to 1
}


def _body_problem(decoded: Any, path: str) -> str | None:
    """The first refusal reason for a decoded JSON body, or None: a non-finite number anywhere, or a
    boolean where one of the route's numeric fields is expected."""
    hit = _first_nonfinite(decoded)
    if hit:
        return f"{hit}: a non-finite number (NaN or Infinity) is not allowed"
    if isinstance(decoded, dict):
        for suffix, fields in _NUMBER_ONLY.items():
            if path.endswith(suffix):
                for f in fields:
                    if isinstance(decoded.get(f), bool):
                        return f"body.{f}: must be a number, not a boolean"
    return None


async def _body_refusal(request: Request) -> str | None:
    """The reason to refuse this request's JSON body, or None. A body that is not JSON is left to
    the route's own validation."""
    raw = await request.body()
    if not raw:
        return None
    try:
        decoded = json.loads(raw)
    except ValueError:
        return None
    return _body_problem(decoded, request.url.path)


async def _refuse_nonfinite(request: Request) -> None:
    """The one place the non-finite policy lives: a 400 naming the field, before any state changes."""
    why = await _body_refusal(request)
    if why:
        raise HTTPException(status_code=400, detail=why)


@contextmanager
def _vignette_load_errors(vid: str):
    """IP-1310 (FS-131 OQ4) — map a refused vignette load to a client error, never a 500:
    invalid content → 400 ``invalid_vignette`` with every problem; unknown id → 404; an id the
    path guard refuses → 400."""
    from spacesim.content.vignette import VignetteValidationError
    try:
        yield
    except VignetteValidationError as exc:
        raise HTTPException(status_code=400, detail={
            "error": "invalid_vignette", "vignette": exc.vignette_id,
            "message": exc.message, "problems": exc.problems,
        }) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"vignette {vid!r} not found") from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
