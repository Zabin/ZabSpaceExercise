"""Force edits and Vignette Creator routes (refactor A6, ``server.py`` move 7).

``register(app, api, g)`` defines on ``app``, verbatim and under the same
``@app.get``/``@app.post``/``@app.put``/``@app.patch``/``@app.delete`` decorators and in their
original relative order, the eleven routes ``create_app`` defined for White force edits and the
Vignette Creator (``IP-1174``): TLE entry, the multi-object TLE/OMM bulk import (``FR-5220``),
lat/long ground-asset entry and the curated ground-site list (``FR-5140``), the Creator's JSON
state read and atomic write (``FR-5120``), asset edit and delete (``FR-5150``), the ground-truth
initial-state preview (``FR-5130``) and the seat-count declaration and read (``FR-5160``). Each
write keeps its ``_finite_json_guard`` dependency and repeats ``_require(sid)`` and
``_require_white(cell)`` in its body (defence in depth, refactor plan §9.3.3 rule 4). None of the
eleven overlaps another route. ``create_app`` calls it once per app, where ``/force/tle`` was; each
handler adds one ``APIRoute`` to ``app.routes``, as before (no ``APIRouter``: refactor plan §9.3
amendment). It imports nothing from ``spacesim.ui_web`` except ``guards`` and ``models``, and never
``server``.
"""

from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException

from spacesim.session.api import Ack
from spacesim.session.inprocess import InProcessSession
from spacesim.ui_web.guards import Guards
from spacesim.ui_web.models import (
    BulkImportRequest,
    CreatorAssetPatchRequest,
    CreatorStateRequest,
    GroundAssetRequest,
    SeatDeclarationRequest,
    TleRequest,
)


def register(app: FastAPI, api: InProcessSession, g: Guards) -> None:
    _require, _require_white = g.require, g.require_white
    _finite_json_guard = g.finite_json_guard

    @app.post("/api/sessions/{sid}/force/tle", dependencies=[Depends(_finite_json_guard)])
    def add_tle(sid: str, req: TleRequest, cell: str | None = None) -> Ack:
        _require(sid); _require_white(cell)
        return api.add_tle(sid, req.id, req.line1, req.line2, owner=req.owner, kind=req.kind)

    @app.post("/api/sessions/{sid}/force/bulk_import", dependencies=[Depends(_finite_json_guard)])
    def bulk_import(sid: str, req: BulkImportRequest, cell: str | None = None) -> list[dict]:
        """IP-1190 (FR-5220) — multi-object TLE/CCSDS OMM (KVN) import, additive alongside
        `force/tle` above. A file recognized as neither format (Design Decision 1) surfaces as
        a 400, not a per-object report."""
        _require(sid); _require_white(cell)
        try:
            return api.bulk_import(sid, req.format, req.content, req.assignments)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    # -- Vignette Creator UI surfaces (IP-1174) --------------------------------
    @app.post("/api/sessions/{sid}/force/ground", dependencies=[Depends(_finite_json_guard)])
    def add_ground_asset(sid: str, req: GroundAssetRequest, cell: str | None = None) -> Ack:
        """FR-5140 — lat/long asset entry, the ground-based sibling of ``force/tle`` above."""
        _require(sid); _require_white(cell)
        return api.add_ground_asset(sid, req.id, req.lat_deg, req.lon_deg,
                                    owner=req.owner, kind=req.kind)

    @app.get("/api/ground_sites")
    def ground_sites() -> list[dict]:
        """FR-5140 — the curated site list offered before free-entry coordinates."""
        from spacesim.content.ground_sites import load_ground_sites
        return load_ground_sites()

    @app.get("/api/sessions/{sid}/creator/state")
    def creator_state(sid: str) -> dict:
        """FR-5120 — the JSON view's read: every asset, exactly as the form UI would also see it."""
        _require(sid)
        return api.creator_state(sid)

    @app.put("/api/sessions/{sid}/creator/state", dependencies=[Depends(_finite_json_guard)])
    def creator_set_state(sid: str, req: CreatorStateRequest, cell: str | None = None) -> Ack:
        """FR-5120 — the JSON view's write: replace the whole asset list atomically."""
        _require(sid); _require_white(cell)
        return api.creator_set_state(sid, req.assets)

    @app.patch("/api/sessions/{sid}/creator/asset/{asset_id}", dependencies=[Depends(_finite_json_guard)])
    def creator_edit_asset(sid: str, asset_id: str, req: CreatorAssetPatchRequest,
                           cell: str | None = None) -> Ack:
        """FR-5150 — the asset menu's edit/reassign operation (owner reassignment is just a
        patch of the ``owner`` field, so no separate reassign route is needed)."""
        _require(sid); _require_white(cell)
        return api.creator_edit_asset(sid, asset_id, req.patch)

    @app.delete("/api/sessions/{sid}/creator/asset/{asset_id}", dependencies=[Depends(_finite_json_guard)])
    def creator_delete_asset(sid: str, asset_id: str, cell: str | None = None) -> Ack:
        """FR-5150 — the asset menu's delete operation."""
        _require(sid); _require_white(cell)
        return api.creator_delete_asset(sid, asset_id)

    @app.get("/api/sessions/{sid}/creator/scene")
    def creator_scene(sid: str) -> dict:
        """FR-5130 — the 2D/3D initial-state preview, ground-truth (no CellController filtering)."""
        _require(sid)
        return api.creator_scene(sid)

    @app.post("/api/sessions/{sid}/creator/seats", dependencies=[Depends(_finite_json_guard)])
    def declare_seats(sid: str, req: SeatDeclarationRequest, cell: str | None = None) -> dict:
        """FR-5160 — seat-count declaration; White-Cell-only. BL-0123 remediation: unlike
        ``roles/assign`` (which is not cell-partitioned at all — ``cell`` there is purely caller
        identity), ``declare_seats`` genuinely needs a distinct *target* cell (white/blue/red),
        carried in ``req.cell``. The caller's own identity is the query-param ``cell``, the same
        convention every other mutating route in this file already uses (``creator_set_state``,
        ``creator_edit_asset``, etc.) — only a White-Cell caller may declare seats for *any*
        target cell, including White's own."""
        _require(sid)
        _require_white(cell)
        return api.declare_seats(sid, req.cell, req.count)

    @app.get("/api/sessions/{sid}/creator/seats")
    def seats_declared(sid: str) -> dict:
        _require(sid)
        return api.seats_declared(sid)
