"""Cell-scoped picture reads (refactor A6, ``server.py`` move 6).

``register(app, api, g)`` defines on ``app``, verbatim and under the same ``@app.get`` decorators
and in their original relative order, the ten cell-scoped reads ``create_app`` defined: the per-cell
mission brief, the activity Gantt feed, coaching notes, conjunction warnings, access windows ahead,
next contacts, the cell view, the scene, the RIC view and alarms. Fog of war stays where it was:
each body passes ``cell`` to the ``api`` method and the session layer filters (CLAUDE.md invariant
3), except ``/conjunctions/{cell}``, which filters by owner inside the route under
``api._locked_read`` and moves unchanged (refactor plan §9.3.6 F1). ``/brief/{cell}`` has no
``_require(sid)`` (``BL-0436``) and keeps none. None of the ten overlaps another route. ``create_app``
calls it once per app, where ``/brief/{cell}`` was; each handler adds one ``APIRoute`` to
``app.routes``, as before (no ``APIRouter``: refactor plan §9.3 amendment). It imports nothing from
``spacesim.ui_web`` except ``guards``, and never ``server``.
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException

from spacesim.session.api import CellView
from spacesim.session.inprocess import InProcessSession
from spacesim.session.scene import SceneView
from spacesim.ui_web.guards import Guards


def register(app: FastAPI, api: InProcessSession, g: Guards) -> None:
    _require = g.require

    @app.get("/api/sessions/{sid}/brief/{cell}")
    def session_brief(sid: str, cell: str) -> dict:
        """Per-cell mission brief: situation, mission, friendly forces, threat picture, deadline,
        ROE, success criteria, tool tips.  Pulls vignette.intro_brief.{cell} + runtime objective
        deadlines + computed ROE.  White sees both cells."""
        return api.session_brief(sid, cell)

    @app.get("/api/sessions/{sid}/activity/{cell}")
    def cell_activity(sid: str, cell: str,
                       past_window_s: int = 1800,
                       future_window_s: int = 7200) -> dict:
        """Cell activity Gantt feed: past + present + scheduled rows for the cell.

        White sees all cells (blue / red / neutral); Blue and Red see only their own
        orders and the started effects on their own assets (category + symptom); a scheduled
        inject is White-only. ``observer`` follows the Observer designation; any other cell is
        refused with 400 (IP-1088, FR-6210).
        """
        _require(sid)
        try:
            return api.cell_activity(sid, cell, past_window_s, future_window_s)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.get("/api/sessions/{sid}/coaching/{cell}")
    def coaching(sid: str, cell: str) -> list[dict]:
        """Former future-work list §11.D.17 — White-Cell coaching notes visible to this cell at world.now."""
        _require(sid)
        return api.coaching_notes(sid, cell)

    @app.get("/api/sessions/{sid}/conjunctions/{cell}")
    def conjunctions(sid: str, cell: str) -> list[dict]:
        """Former future-work list §11.C.14 — upcoming close-approach warnings.  Filtered to assets the cell owns."""
        _require(sid)
        # Audit Jun 2026 §D10 — hold the session lock through the iteration so a
        # concurrent mutation can't raise ``dict changed size during iteration``.
        with api._locked_read(sid) as mgr:
            out = []
            for c in list(mgr.world.conjunctions):
                a_owner = (mgr.world.assets.get(c.get("a", "")) or
                           type("X", (), {"owner": None})).owner
                b_owner = (mgr.world.assets.get(c.get("b", "")) or
                           type("X", (), {"owner": None})).owner
                if cell in ("white",) or cell in (a_owner, b_owner):
                    out.append({**c, "now": mgr.world.now})
            return out

    @app.get("/api/sessions/{sid}/windows/{cell}/{asset}")
    def windows_ahead(sid: str, cell: str, asset: str) -> dict:
        _require(sid)
        r = api.windows_ahead(sid, cell, asset)
        if r is None:
            raise HTTPException(status_code=404, detail="no windows for this asset (fog/ownership)")
        return r

    @app.get("/api/sessions/{sid}/next_contacts/{cell}")
    def next_contacts(sid: str, cell: str) -> dict:
        """Fleet-rail countdown: next command/telemetry contact time per own satellite."""
        _require(sid)
        return api.next_contacts(sid, cell)

    @app.get("/api/sessions/{sid}/view/{cell}")
    def get_view(sid: str, cell: str) -> CellView:
        _require(sid)
        return api.get_view(sid, cell)  # fog applied server-side

    @app.get("/api/sessions/{sid}/scene/{cell}")
    def get_scene(sid: str, cell: str) -> SceneView:
        _require(sid)
        return api.get_scene(sid, cell)  # render-from-custody belief geometry

    @app.get("/api/sessions/{sid}/ric_view/{cell}")
    def get_ric_view(sid: str, cell: str, origin: str, chase: str | None = None,
                     target: str | None = None) -> dict:
        """IP-1300 (FR-8210/FR-8220) — live RIC-frame relative-motion view about ``origin``,
        plus an unbanded CATS phase-angle readout when both ``chase`` and ``target`` are given.
        Fog applied server-side (own assets + own Tracks only); ``white`` reads ground truth via
        the god-view path. An out-of-custody selection is a 404, like ``/telemetry``."""
        _require(sid)
        try:
            return api.get_ric_view(sid, cell, origin, chase=chase, target=target)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc))

    @app.get("/api/sessions/{sid}/alarms/{cell}")
    def alarms(sid: str, cell: str) -> list:
        _require(sid)
        return api.alarms(sid, cell)
