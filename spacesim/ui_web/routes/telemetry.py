"""Per-asset telemetry routes (refactor A6, ``server.py`` move 5).

``register(app, api, g)`` defines on ``app``, verbatim and under the same ``@app.get`` decorators
and in their original order, the five routes ``create_app`` defined for a cell's per-asset
telemetry: the current snapshot, its CSV export over a sim-time span (``FR-2320``), the parameter
series, the manoeuvre ledger and its CSV export (``FR-1320``). ``…/export.csv`` stays declared
before ``…/{param}`` so that "export.csv" is never captured as a parameter id (refactor plan §9.3.3
rule 5: the overlapping pair sits in this one module). Each read is fog-scoped by the session layer
(own assets only, White sees any; 404 otherwise). ``create_app`` calls it once per app, where
``/telemetry/{cell}/{asset}`` was; each handler adds one ``APIRoute`` to ``app.routes``, as before
(no ``APIRouter``: refactor plan §9.3 amendment). It imports nothing from ``spacesim.ui_web`` except
``guards``, and never ``server``.
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import PlainTextResponse

from spacesim.session.inprocess import InProcessSession
from spacesim.ui_web.guards import Guards


def register(app: FastAPI, api: InProcessSession, g: Guards) -> None:
    _require = g.require

    @app.get("/api/sessions/{sid}/telemetry/{cell}/{asset}")
    def telemetry(sid: str, cell: str, asset: str) -> dict:
        _require(sid)
        r = api.get_telemetry(sid, cell, asset)
        if r is None:
            raise HTTPException(status_code=404, detail="no telemetry for this asset (fog/ownership)")
        return r

    # IP-1260 (FR-2320) — declared BEFORE the /{param} series route so "export.csv" is never
    # captured as a parameter id.
    @app.get("/api/sessions/{sid}/telemetry/{cell}/{asset}/export.csv", response_class=PlainTextResponse)
    def telemetry_export_csv(sid: str, cell: str, asset: str, t1: str | None = None,
                             t2: str | None = None,
                             interval_s: float | None = Query(None, gt=0)) -> str:
        """IP-1260 (FR-2320) — the cell's own telemetry for one asset over a sim-time span, as CSV
        (one row per sampled instant x parameter). Fog-scoped identically to
        `/telemetry/{cell}/{asset}` (own assets only, White sees any; 404 otherwise). Omitted
        bounds default to the recorded range; a partially out-of-range span is clamped, a wholly
        out-of-range one is a 400 (same rule as `/ephemeris`). IP-1262: a request whose sampling
        would exceed `ephemeris.MAX_EXPORT_SAMPLES` instants is also a 400 naming the ceiling.
        IP-1089 (FR-7450): `t1`/`t2` are an ISO-8601 UTC timestamp (`...Z` or `+00:00`) or integer
        microseconds; anything else is a 400 naming the bound and the reason."""
        _require(sid)
        try:
            rows = api.telemetry_export(sid, cell, asset, t1=t1, t2=t2, interval_s=interval_s)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
        if rows is None:
            raise HTTPException(status_code=404, detail="no telemetry for this asset (fog/ownership)")
        import csv
        import io
        cols = ["t", "utc", "asset", "subsystem", "param", "value", "unit", "status"]
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(cols)
        for row in rows:
            w.writerow(["" if row[k] is None else row[k] for k in cols])
        return buf.getvalue()

    @app.get("/api/sessions/{sid}/telemetry/{cell}/{asset}/{param}")
    def telemetry_series(sid: str, cell: str, asset: str, param: str,
                         t0: int | None = None, t1: int | None = None,
                         # Audit Jun 2026 §D6 — bound n to prevent CPU/memory DoS.
                         n: int = Query(120, ge=2, le=2000),
                         nominal: bool = False) -> dict:
        _require(sid)
        r = api.get_series(sid, cell, asset, param, t0=t0, t1=t1, n=n, nominal=nominal)
        if r is None:
            raise HTTPException(status_code=404, detail="no such telemetry series")
        return r

    @app.get("/api/sessions/{sid}/maneuver_ledger/{cell}/{asset}")
    def maneuver_ledger(sid: str, cell: str, asset: str) -> list[dict]:
        """IP-1250 (FR-1320) — per-asset manoeuvre ledger; fog-scoped identically to
        `/telemetry/{cell}/{asset}` (own assets only, White sees any)."""
        _require(sid)
        r = api.maneuver_ledger(sid, cell, asset)
        if r is None:
            raise HTTPException(status_code=404, detail="no maneuver ledger for this asset (fog/ownership)")
        return r

    @app.get("/api/sessions/{sid}/maneuver_ledger/{cell}/{asset}/export.csv", response_class=PlainTextResponse)
    def maneuver_ledger_export_csv(sid: str, cell: str, asset: str) -> str:
        """IP-1250 (FR-1320) — the same ledger rows, serialized as CSV."""
        _require(sid)
        rows = api.maneuver_ledger(sid, cell, asset)
        if rows is None:
            raise HTTPException(status_code=404, detail="no maneuver ledger for this asset (fog/ownership)")
        import csv
        import io
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["t", "cost", "purpose_tag", "remaining_delta_v_ms"])
        for row in rows:
            w.writerow([row["t"], row["cost"], row["purpose_tag"], row["remaining_delta_v_ms"]])
        return buf.getvalue()
