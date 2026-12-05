"""AAR and ground-truth routes (refactor A6, ``server.py`` move 4).

``register(app, api, g)`` defines on ``app``, verbatim and under the same ``@app.get``/``@app.post``
decorators, the fourteen routes ``create_app`` defined for the ground-truth reads (``/godview``,
``/eventlog``, ``/objectives``), the after-action review and its CSV and JSON exports, the
variable-speed AAR playback (``_playback_ack`` maps a playback seat refusal to a 403, ``FR-7340``)
and the competency assessment, over the ``api`` and guards it is given. ``create_app`` calls it once
per app, where ``/godview`` was; each handler adds one ``APIRoute`` to ``app.routes``, as before (no
``APIRouter``: refactor plan §9.3 amendment). The no-cell reads expose ground truth by design
(``FR-6220``, CLAUDE.md trust model). It imports nothing from ``spacesim.ui_web`` except ``guards``
and ``models``, and never ``server``.
"""

from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import PlainTextResponse

from spacesim.session.api import Ack
from spacesim.session.inprocess import (
    PLAYBACK_REFUSED,
    InProcessSession,
    PlaybackSeatRefused,
)
from spacesim.ui_web.guards import Guards
from spacesim.ui_web.models import (
    PlaybackAdvanceRequest,
    PlaybackSpeedRequest,
    PlaybackStartRequest,
    PlaybackViewpointRequest,
)


def register(app: FastAPI, api: InProcessSession, g: Guards) -> None:
    _require, _playback_finite_guard = g.require, g.playback_finite_guard

    @app.get("/api/sessions/{sid}/godview")
    def get_godview(sid: str) -> dict:
        _require(sid)
        return api.get_godview(sid).model_dump()

    @app.get("/api/sessions/{sid}/eventlog")
    def get_eventlog(sid: str, since_seq: int = 0) -> list:
        _require(sid)
        return [e.model_dump() for e in api.get_eventlog(sid, since_seq)]

    @app.get("/api/sessions/{sid}/objectives")
    def objectives(sid: str) -> dict:
        _require(sid)
        return api.objectives(sid)

    @app.get("/api/sessions/{sid}/aar")
    def aar_report(sid: str):
        _require(sid)
        return api.aar_report(sid)

    @app.get("/api/sessions/{sid}/aar/objectives")
    def aar_objectives_at(sid: str, seq: int | None = None) -> dict:
        _require(sid)
        return api.aar_objectives_at(sid, seq)

    @app.get("/api/sessions/{sid}/aar/at")
    def aar_snapshot_at(sid: str, seq: int | None = None) -> dict:
        _require(sid)
        return api.aar_snapshot_at(sid, seq)

    @app.get("/api/sessions/{sid}/aar/export.csv", response_class=PlainTextResponse)
    def aar_export_csv(sid: str) -> str:
        """Download the AAR as CSV for downstream PME analysis (former future-work list §10.E.20)."""
        from spacesim.session.aar import export_csv
        _require(sid)
        return export_csv(api.aar_report(sid))

    @app.get("/api/sessions/{sid}/aar/export.json")
    def aar_export_json(sid: str) -> dict:
        """Download the AAR as JSON (former future-work list §10.E.20). Mirrors /aar but pinned filename."""
        _require(sid)
        return api.aar_report(sid).model_dump()

    def _playback_ack(ack: Ack) -> Ack:
        """IP-1077 — an Ack refused by the playback seat rule is a 403, not a 200 ``ok: false``."""
        if not ack.ok and (ack.reason or "").startswith(PLAYBACK_REFUSED):
            raise HTTPException(status_code=403, detail=ack.reason)
        return ack

    @app.post("/api/sessions/{sid}/aar/playback/start", dependencies=[Depends(_playback_finite_guard)])
    def playback_start(sid: str, req: PlaybackStartRequest, cell: str | None = None) -> Ack:
        """IP-1280 (FR-7330) — start (or replace) this session's variable-speed AAR playback,
        from ground truth or a named cell's fog-of-war-respecting viewpoint; rejected at the
        request boundary if the cell did not participate in the recorded exercise.
        IP-1077 (FR-7340) — seat rule via the ``cell`` query seat: White any viewpoint, a player
        only its own cell, Observer/no seat refused (403, before any other check)."""
        _require(sid)
        return _playback_ack(api.playback_start(sid, req.viewpoint, req.speed, seat=cell))

    @app.post("/api/sessions/{sid}/aar/playback/advance", dependencies=[Depends(_playback_finite_guard)])
    def playback_advance(sid: str, req: PlaybackAdvanceRequest, cell: str | None = None) -> dict:
        """IP-1077 — White, or a player while the viewpoint is its own cell; else 403."""
        _require(sid)
        try:
            r = api.playback_advance(sid, req.dt_s, seat=cell)
        except PlaybackSeatRefused as exc:
            raise HTTPException(status_code=403, detail=str(exc))
        except ValueError as exc:          # IP-1082 (F2) — an advance that overflows is a 400, never a 500
            raise HTTPException(status_code=400, detail=str(exc))
        if r is None:
            raise HTTPException(status_code=404, detail="no playback session — call .../playback/start first")
        return r

    @app.get("/api/sessions/{sid}/aar/playback/state")
    def playback_state(sid: str, cell: str | None = None) -> dict:
        """IP-1077 — White or Observer, or a player while the viewpoint is its own cell; else 403."""
        _require(sid)
        try:
            r = api.playback_state(sid, seat=cell)
        except PlaybackSeatRefused as exc:
            raise HTTPException(status_code=403, detail=str(exc))
        if r is None:
            raise HTTPException(status_code=404, detail="no playback session — call .../playback/start first")
        return r

    @app.post("/api/sessions/{sid}/aar/playback/viewpoint", dependencies=[Depends(_playback_finite_guard)])
    def playback_set_viewpoint(sid: str, req: PlaybackViewpointRequest, cell: str | None = None) -> Ack:
        """Design Decision 1 — a viewpoint switch continues from the same simulated moment.
        IP-1077 — White any viewpoint, a player only its own cell; else 403."""
        _require(sid)
        return _playback_ack(api.playback_set_viewpoint(sid, req.viewpoint, seat=cell))

    @app.post("/api/sessions/{sid}/aar/playback/speed", dependencies=[Depends(_playback_finite_guard)])
    def playback_set_speed(sid: str, req: PlaybackSpeedRequest, cell: str | None = None) -> Ack:
        """IP-1077 — White, or a player while the viewpoint is its own cell; else 403."""
        _require(sid)
        return _playback_ack(api.playback_set_speed(sid, req.speed, seat=cell))

    @app.get("/api/sessions/{sid}/assessment")
    def assessment_report(sid: str) -> dict:
        """Competency assessment rubric report (IP-2010, FS-201) — per-cell/per-exercise, both
        cells side-by-side, never a composite score. A ground-truth, no-cell-binding endpoint like
        /aar and /objectives (CLAUDE.md's LAN trust model note applies identically here)."""
        _require(sid)
        return api.assessment_report(sid)
