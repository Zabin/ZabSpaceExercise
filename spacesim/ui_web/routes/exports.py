"""TLE and ephemeris export routes (refactor A6, ``server.py`` move 5).

``register(app, api, g)`` defines on ``app``, verbatim and under the same ``@app.get`` decorators
and in their original relative order, the three routes ``create_app`` defined for the TLE export
(``FR-7440``), the ground-truth ephemeris export (``/ephemeris/truth``, a no-cell read that exposes
ground truth by design, ``FR-6220``, ``FR-7410``) and a cell's own believed ephemeris
(``/ephemeris/{cell}``, fog-scoped by the session layer, ``FR-7420``). ``/ephemeris/truth`` stays
declared before ``/ephemeris/{cell}`` so that "truth" is never captured as a cell (refactor plan
§9.3.3 rule 5: the overlapping pair sits in this one module). ``create_app`` calls it once per app,
where ``/tle/{cell}`` was; each handler adds one ``APIRoute`` to ``app.routes``, as before (no
``APIRouter``: refactor plan §9.3 amendment). It imports nothing from ``spacesim.ui_web`` except
``guards``, and never ``server``.
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse

from spacesim.session import ephemeris
from spacesim.session.inprocess import InProcessSession
from spacesim.ui_web.guards import Guards


def register(app: FastAPI, api: InProcessSession, g: Guards) -> None:
    _require = g.require

    @app.get("/api/sessions/{sid}/tle/{cell}")
    def get_tle(sid: str, cell: str, object_id: str) -> dict:
        """IP-1211 (FR-7440) — quick, copyable current-epoch TLE for one satellite. Fog applied
        server-side: a cell exports its own satellites from their actual orbit (IP-1212, FR-7440
        as amended) and any other satellite only from its own Track; ``white`` reads ground truth
        via the god-view path. Any rejection (another side's satellite with no track, no estimate,
        unknown id, no orbit, unrepresentable orbit) is a 404 with the reason, like ``/ric_view``."""
        _require(sid)
        try:
            return api.get_tle(sid, cell, object_id)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc))

    @app.get("/api/sessions/{sid}/ephemeris/truth", response_class=PlainTextResponse)
    def ephemeris_truth(sid: str, object_id: str, reference_id: str, t1: str, t2: str,
                         interval_s: float | None = None, format: str = "csv") -> str:
        """IP-1210 (FR-7410) — ground-truth ephemeris export over a time span, ECI + RIC. A
        no-cell, White-Cell-only endpoint (`FR-6220`), like `/godview`/`/eventlog`/`/aar*`.
        IP-1262: a non-finite or non-positive `interval_s`, or sampling over
        `ephemeris.MAX_EXPORT_SAMPLES` instants, is a 400. IP-1089 (FR-7450): `t1`/`t2` are an
        ISO-8601 UTC timestamp or integer microseconds; a bad bound is a 400 naming it."""
        _require(sid)
        try:
            rows = api.truth_ephemeris(sid, object_id, reference_id, t1, t2, interval_s=interval_s)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
        if format == "oem":
            return ephemeris.write_oem(rows, object_id)
        if format == "ric":
            # FR-7430 — the companion RIC-specific export, alongside "oem" (ECI-only, CCSDS-
            # conformant) and the default "csv" (which already carries both ECI and RIC).
            return ephemeris.write_ric_csv(rows)
        return ephemeris.write_csv(rows)

    @app.get("/api/sessions/{sid}/ephemeris/{cell}", response_class=PlainTextResponse)
    def ephemeris_cell_observed(sid: str, cell: str, object_id: str, reference_id: str,
                                t1: str, t2: str, interval_s: float | None = None,
                                format: str = "csv") -> str:
        """IP-1210 (FR-7420) — `cell`'s own believed ephemeris over a time span, ECI + RIC. Same
        fog-of-war trust level as every other cell-scoped read (`/view/{cell}`, `/scene/{cell}`).
        IP-1262: a non-finite or non-positive `interval_s`, or sampling over
        `ephemeris.MAX_EXPORT_SAMPLES` instants, is a 400. IP-1089 (FR-7450): `t1`/`t2` are an
        ISO-8601 UTC timestamp or integer microseconds; a bad bound is a 400 naming it."""
        _require(sid)
        try:
            rows = api.cell_observed_ephemeris(sid, cell, object_id, reference_id, t1, t2,
                                               interval_s=interval_s)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
        if format == "oem":
            return ephemeris.write_oem(rows, object_id)
        if format == "ric":
            return ephemeris.write_ric_csv(rows)
        return ephemeris.write_csv(rows)
