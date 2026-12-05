"""Refactor A6, `ui_web/server.py` move 0 — characterization pins for the router split.

`docs/pipeline/refactor-plan.md` §9.3.5 names four pins that must exist before any handler leaves
`server.py`, so each later move (§9.3.4) can be judged mechanically. They pin what the server
**does today**, including behaviour the backlog already records as a defect; such pins name the
backlog row, and the package that fixes the row updates the pin in the same pull request.

* **P1 Route table** — every API route, sorted by path then method: methods, path, name,
  response model, status code, response class, ``include_in_schema``, the guard dependencies in
  order and every parameter (path, query, body and the guards' own), then FastAPI's four routes
  and the static mount; plus the counts (92 API routes, 42 of them mutating, 97 entries).
  Compared with the generated file ``baseline/route_table.json``.
* **P2 Order** — the only order that decides anything: for two routes sharing a method whose paths
  can match the same URL, the one with a literal where the other has a parameter is registered
  first; the static mount is the last entry of ``app.routes``. Assertions, no file.
* **P3 OpenAPI** — ``app.openapi()`` with each operation's ``description`` (the handler docstring)
  removed, dumped with sorted keys. Compared with ``baseline/openapi.json``.
* **P4 Seat matrix** — every mutating route of the live table has an entry in ``SEAT_POLICY``
  (a route without one fails); for each route and each seat (none, blue, red, observer, white) the
  status the current code gives is pinned in ``EXPECTED_STATUS``, and 403 appears exactly where the
  policy says and nowhere else, with the policy's own refusal wording. Plus the three seat-checked
  reads (``controller_view``, ``roles/scope?seat=``, ``aar/playback/state``), an unknown session
  answering 404 before any seat check on every ``{sid}`` route (one recorded exception,
  ``BL-0436``), ``create_app(api).state.api is api`` and the import surface.
* **P5 Import surface** (an addition to §9.3.5, cheap and move-invariant) — the set of
  ``spacesim`` names the ``ui_web`` package imports from outside itself (function-local imports
  included), and that no ``ui_web`` module imports ``spacesim.ui_web.server``.

The seat rules are rejection rules at the client-asserted-seat level, not authentication
(CLAUDE.md trust model): ``FR-4310`` (clock), ``FR-4320`` (the other White controls, creation),
``FR-6510`` (the Observer seat is read-only), ``FR-7340`` (AAR playback), ``FR-3510`` /
``FR-3520`` (the seat-specific role-scope read), ``FR-6220`` (the no-cell truth reads).

Re-blessing P1 and P3 (refactor plan §3, the same rule as the behaviour baseline): a
behaviour-preserving packet must leave both files byte-identical (``git diff --exit-code
spacesim/tests/baseline/``). A package that deliberately changes a route, a parameter or a schema,
or a dependency refresh (``NFR-1510``: FastAPI and pydantic render both files), rewrites them with

    SPACESIM_REBLESS_SERVER_PINS=1 python3 -m pytest spacesim/tests/test_server_route_pins.py

then runs the module again without the variable, and says in its pull request why they changed.
P2, P4 and P5 have no file: a deliberate change edits the tables below.
"""

from __future__ import annotations

import ast
import json
import os
import typing
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from starlette.routing import Mount

from spacesim.session.inprocess import PLAYBACK_REFUSED, InProcessSession
from spacesim.ui_web.server import app as module_app
from spacesim.ui_web.server import create_app

BASELINE_DIR = Path(__file__).resolve().parent / "baseline"
ROUTE_TABLE_FILE = BASELINE_DIR / "route_table.json"
OPENAPI_FILE = BASELINE_DIR / "openapi.json"
REBLESS_ENV = "SPACESIM_REBLESS_SERVER_PINS"
UI_WEB_DIR = Path(__file__).resolve().parents[1] / "ui_web"

SEATS = (None, "blue", "red", "observer", "white")
VIGNETTE = "training-basics"


@pytest.fixture(scope="module")
def app() -> FastAPI:
    return create_app(InProcessSession())


def _api_routes(app: FastAPI) -> list[APIRoute]:
    return [r for r in app.routes if isinstance(r, APIRoute)]


def _mutating(route: APIRoute) -> bool:
    return bool(route.methods - {"GET", "HEAD"})


# == P1: the route table =============================================================================
def _fmt(tp: object) -> str:
    """A stable text form of an annotation: classes by bare name (so a model that moves to another
    module keeps its entry), generics and unions rebuilt from their parts."""
    if tp is None or tp is type(None):
        return "None"
    origin, args = typing.get_origin(tp), typing.get_args(tp)
    if origin is typing.Literal:
        return "Literal[" + ", ".join(repr(a) for a in args) + "]"
    if origin is typing.Union or (origin is not None and getattr(origin, "__name__", "") == "UnionType"):
        return " | ".join(_fmt(a) for a in args)
    if origin is not None:
        return f"{_fmt(origin)}[{', '.join(_fmt(a) for a in args)}]"
    if isinstance(tp, type):
        return tp.__qualname__
    return repr(tp)


def _param(where: str, field) -> dict:
    info = field.field_info
    required = info.is_required()
    return {
        "in": where,
        "name": field.name,
        "alias": field.alias,
        "required": required,
        "default": None if required else repr(info.default),
        "annotation": _fmt(info.annotation),
    }


def _params(dependant) -> list[dict]:
    out = [_param("path", f) for f in dependant.path_params]
    out += [_param("query", f) for f in dependant.query_params]
    out += [_param("header", f) for f in dependant.header_params]
    out += [_param("cookie", f) for f in dependant.cookie_params]
    out += [_param("body", f) for f in dependant.body_params]
    return out


def _response_class(route: APIRoute) -> str:
    rc = route.response_class
    inner = getattr(rc, "value", None)
    if inner is not None:                       # FastAPI's DefaultPlaceholder
        return f"default({inner.__name__})"
    return rc.__name__


def route_table(app: FastAPI) -> dict:
    api = []
    for r in sorted(_api_routes(app), key=lambda r: (r.path, sorted(r.methods))):
        api.append({
            "methods": sorted(r.methods),
            "path": r.path,
            "name": r.name,
            "operation_id": r.unique_id,
            "response_model": _fmt(r.response_model) if r.response_model is not None else None,
            "status_code": r.status_code,
            "response_class": _response_class(r),
            "include_in_schema": r.include_in_schema,
            "guards": [d.call.__name__ for d in r.dependant.dependencies],
            "params": _params(r.dependant),
            "guard_params": [
                {"guard": d.call.__name__, "params": _params(d)} for d in r.dependant.dependencies
            ],
        })
    other = []
    for r in app.routes:
        if isinstance(r, APIRoute):
            continue
        if isinstance(r, Mount):
            other.append({"kind": "mount", "path": r.path, "name": r.name,
                          "app": type(r.app).__name__, "html": getattr(r.app, "html", None),
                          "directory": Path(str(getattr(r.app, "directory", ""))).name})
        else:
            other.append({"kind": type(r).__name__, "path": r.path, "name": r.name,
                          "methods": sorted(getattr(r, "methods", None) or []),
                          "include_in_schema": getattr(r, "include_in_schema", None)})
    other.sort(key=lambda e: (e["path"], e["name"]))
    mutating = [r for r in _api_routes(app) if _mutating(r)]
    methods: dict[str, int] = {}
    for r in _api_routes(app):
        for m in r.methods:
            methods[m] = methods.get(m, 0) + 1
    counts = {"api_routes": len(api), "mutating_routes": len(mutating),
              "entries": len(app.routes), "by_method": dict(sorted(methods.items()))}
    return {"counts": counts, "api_routes": api, "other_entries": other}


def _dump(obj: object) -> str:
    return json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def _compare_or_rebless(path: Path, text: str) -> None:
    if os.environ.get(REBLESS_ENV) == "1":
        path.write_text(text, encoding="utf-8")
        return
    assert path.exists(), f"{path.name} is missing; generate it with {REBLESS_ENV}=1 (module docstring)"
    committed = path.read_text(encoding="utf-8")
    if committed != text:
        import difflib
        diff = "".join(list(difflib.unified_diff(committed.splitlines(True), text.splitlines(True),
                                                 "committed", "live", n=2))[:80])
        pytest.fail(f"{path.name} differs from the live app (refactor plan §9.3.5); first lines of "
                    f"the diff:\n{diff}")


@pytest.mark.verifies("NFR-2800", "NFR-2300")
def test_p1_route_table_matches_the_committed_baseline(app):
    _compare_or_rebless(ROUTE_TABLE_FILE, _dump(route_table(app)))


@pytest.mark.verifies("NFR-2800", "NFR-2300")
def test_p1_counts_and_unique_names(app):
    """The numbers the split plan was written against (§9.3.1): 92 API routes (50 GET; 42 mutating:
    39 POST, 1 PUT, 1 PATCH, 1 DELETE), FastAPI's four routes and the mount, 97 entries."""
    t = route_table(app)["counts"]
    assert t == {"api_routes": 92, "mutating_routes": 42, "entries": 97,
                 "by_method": {"DELETE": 1, "GET": 50, "PATCH": 1, "POST": 39, "PUT": 1}}
    names = [r.name for r in _api_routes(app)]
    assert len(set(names)) == len(names), "route names must stay unique"
    assert all(len(r.methods) == 1 for r in _api_routes(app))


# == P2: the order that matters ======================================================================
def _segments(path: str) -> list[str]:
    return path.strip("/").split("/")


def _is_param(seg: str) -> bool:
    return seg.startswith("{") and seg.endswith("}")


def _overlap(a: str, b: str) -> bool:
    sa, sb = _segments(a), _segments(b)
    return len(sa) == len(sb) and all(x == y or _is_param(x) or _is_param(y) for x, y in zip(sa, sb))


def overlapping_pairs(app: FastAPI) -> list[tuple[APIRoute, APIRoute]]:
    """Every (more specific, less specific) pair of routes that share a method and can match the
    same URL, derived from the live table."""
    routes = _api_routes(app)
    pairs = []
    for i, a in enumerate(routes):
        for b in routes[i + 1:]:
            if not (a.methods & b.methods) or not _overlap(a.path, b.path):
                continue
            sa, sb = _segments(a.path), _segments(b.path)
            a_lit = [k for k, (x, y) in enumerate(zip(sa, sb)) if x != y and not _is_param(x)]
            b_lit = [k for k, (x, y) in enumerate(zip(sa, sb)) if x != y and not _is_param(y)]
            assert not (a_lit and b_lit), f"crossing overlap {a.path} / {b.path}: no order decides it"
            pairs.append((a, b) if a_lit else (b, a))
    return pairs


@pytest.mark.verifies("NFR-2800", "FR-6220")
def test_p2_a_literal_route_is_registered_before_the_parameter_route_it_overlaps(app):
    pairs = overlapping_pairs(app)
    index = {id(r): k for k, r in enumerate(app.routes)}
    for specific, general in pairs:
        assert index[id(specific)] < index[id(general)], (
            f"{sorted(specific.methods)} {specific.path} must be registered before {general.path}")
    # The two pairs §9.3.3 rule 5 names, so a change in the overlap set is seen, not just obeyed.
    assert sorted((s.path, g.path) for s, g in pairs) == [
        ("/api/sessions/{sid}/ephemeris/truth", "/api/sessions/{sid}/ephemeris/{cell}"),
        ("/api/sessions/{sid}/telemetry/{cell}/{asset}/export.csv",
         "/api/sessions/{sid}/telemetry/{cell}/{asset}/{param}"),
    ]


@pytest.mark.verifies("NFR-2800")
def test_p2_the_static_mount_is_the_last_entry(app):
    last = app.routes[-1]
    assert isinstance(last, Mount) and last.name == "static" and last.path == ""
    assert sum(isinstance(r, Mount) for r in app.routes) == 1


@pytest.mark.verifies("NFR-2800", "FR-6220")
def test_p2_the_literal_routes_win_when_served(app):
    """The order checked by behaviour, not by index: ``ephemeris/truth`` answers with Red's
    ground-truth row (served as ``ephemeris/{cell}`` with cell ``truth`` it would be a header with
    no row), and ``…/export.csv`` answers as Blue's CSV export (as a series it would be a 404)."""
    c = TestClient(app, raise_server_exceptions=False)
    sid = c.post("/api/sessions?cell=white", json={"vignette_id": VIGNETTE, "seed": 1}).json()["session"]
    now = str(c.get(f"/api/sessions/{sid}/godview").json()["now"])
    span = {"object_id": "RED-TGT", "reference_id": "ISR-EO-1", "t1": now, "t2": now}
    truth = c.get(f"/api/sessions/{sid}/ephemeris/truth", params=span)
    assert truth.status_code == 200
    assert truth.text.startswith("t_iso,") and len(truth.text.splitlines()) == 2
    export = c.get(f"/api/sessions/{sid}/telemetry/blue/ISR-EO-1/export.csv")
    assert export.status_code == 200
    assert export.text.startswith("t,utc,asset,subsystem,param,value,unit,status")


# == P3: the OpenAPI document ========================================================================
def openapi_document(app: FastAPI) -> dict:
    doc = json.loads(json.dumps(app.openapi()))
    for ops in doc.get("paths", {}).values():
        for op in ops.values():
            if isinstance(op, dict):
                op.pop("description", None)
    return doc


@pytest.mark.verifies("NFR-2800", "NFR-2300")
def test_p3_openapi_matches_the_committed_baseline(app):
    _compare_or_rebless(OPENAPI_FILE, _dump(openapi_document(app)))


@pytest.mark.verifies("NFR-2800")
def test_p3_operation_ids_are_unique_and_cover_every_schema_route(app):
    doc = openapi_document(app)
    ids = [op["operationId"] for ops in doc["paths"].values() for op in ops.values()]
    assert len(ids) == len(set(ids)) == 92


# == P4: the seat matrix =============================================================================
# Policy per mutating route (refactor plan §9.3.1, "Seat and role checks, as built"):
#   white          403 unless the query seat is white (FR-4310 clock, FR-4320 the other controls)
#   white-inject   the same, with the inject queue's own wording (FR-4320, IP-1066)
#   create         403 when the query names blue, red or observer; no seat is allowed (FR-4320, IP-1072)
#   observer-body  403 when the body's ``cell`` is observer (FR-6510, IP-1130)
#   observer-path  403 when the path's ``{cell}`` is observer (FR-6510); "no seat" does not apply
#   playback       the playback seat rule (FR-7340, IP-1077), so the 403 set depends on the
#                  playback's state; the probe order makes it deterministic and it is listed per route
WHITE, INJECT, CREATE, OBS_BODY, OBS_PATH, PLAYBACK = (
    "white", "white-inject", "create", "observer-body", "observer-path", "playback")

REFUSED_BY_POLICY = {
    WHITE: {None, "blue", "red", "observer"},
    INJECT: {None, "blue", "red", "observer"},
    CREATE: {"blue", "red", "observer"},
    OBS_BODY: {"observer"},
    OBS_PATH: {"observer"},
}
WORDING = {
    WHITE: "White Cell control: refused unless the request names the white seat",
    INJECT: "only White Cell may ",
    CREATE: "White Cell control: sessions are created by the white seat, not the ",
    OBS_BODY: "the Observer seat is read-only",
    OBS_PATH: "the Observer seat is read-only",
    PLAYBACK: PLAYBACK_REFUSED,
}


def _cellbody(**extra):
    def body(seat):
        return {**({"cell": seat} if seat is not None else {}), **extra}
    return body


def _fixed(value):
    return lambda seat: value


S = "/api/sessions/{sid}"
# (method, path) -> (policy, body for a seat or None for no body). Bodies are chosen so a request
# the seat rule lets through is refused later, or changes nothing a later probe depends on except
# where the probe order is part of the pin (playback; start and red_step run for White last).
# White-guard routes get an incomplete body ({}), so the 403 seen is the guard's, answered before
# body validation; the repeated ``_require_white`` in each handler body (defence in depth, §9.3.3
# rule 4) sits behind the guard and no request can observe it: the source comparison of each move
# (§9.3.4) is what keeps it, not this pin.
SEAT_POLICY: dict[tuple[str, str], tuple[str, object]] = {
    ("POST", "/api/sessions"): (CREATE, _fixed({"vignette_id": VIGNETTE, "seed": 1})),
    ("POST", "/api/sessions/draft"): (CREATE, _fixed({})),
    ("POST", "/api/sessions/load_save"): (WHITE, _fixed({})),
    ("POST", f"{S}/observer/view"): (WHITE, _fixed({})),
    ("POST", f"{S}/roles/assign"): (WHITE, _fixed({})),
    ("POST", f"{S}/save_vignette"): (WHITE, _fixed({})),
    ("POST", f"{S}/clock"): (WHITE, _fixed({})),
    ("POST", f"{S}/param"): (WHITE, _fixed({})),
    ("POST", f"{S}/start"): (WHITE, None),
    ("POST", f"{S}/step"): (WHITE, _fixed({})),
    ("POST", f"{S}/advance"): (WHITE, _fixed({})),
    ("POST", f"{S}/rewind"): (WHITE, _fixed({})),
    ("POST", f"{S}/undo"): (WHITE, _fixed({})),
    ("POST", f"{S}/inject"): (WHITE, _fixed({})),
    ("POST", f"{S}/force/tle"): (WHITE, _fixed({})),
    ("POST", f"{S}/force/bulk_import"): (WHITE, _fixed({})),
    ("POST", f"{S}/force/ground"): (WHITE, _fixed({})),
    ("PUT", f"{S}/creator/state"): (WHITE, _fixed({})),
    ("PATCH", f"{S}/creator/asset/{{asset_id}}"): (WHITE, _fixed({})),
    ("DELETE", f"{S}/creator/asset/{{asset_id}}"): (WHITE, None),
    ("POST", f"{S}/creator/seats"): (WHITE, _fixed({})),
    ("POST", f"{S}/red_step"): (WHITE, None),
    ("POST", f"{S}/injects/{{handle}}/cancel"): (INJECT, None),
    ("POST", f"{S}/injects/{{handle}}/edit"): (INJECT, _fixed({})),
    ("POST", f"{S}/order"): (OBS_BODY, _cellbody(actor="nosuch-asset", action="observe")),
    ("POST", f"{S}/order/validate"): (OBS_BODY, _cellbody(actor="nosuch-asset", action="observe")),
    ("POST", f"{S}/preview/consequence"): (OBS_BODY, _cellbody(actor="nosuch-asset", action="observe")),
    ("POST", f"{S}/maneuver/compute"): (OBS_BODY, _cellbody(actor="nosuch-asset", mode="eci")),
    ("POST", f"{S}/jam/compute"): (OBS_BODY, _cellbody(actor="nosuch-asset")),
    ("POST", f"{S}/engage/compute"): (OBS_BODY, _cellbody(actor="nosuch-asset", target="nosuch-target")),
    ("POST", f"{S}/cyber/compute"): (OBS_BODY, _cellbody(actor="nosuch-asset", target="nosuch-target")),
    ("POST", f"{S}/sigint/compute"): (OBS_BODY, _cellbody(actor="nosuch-asset")),
    ("POST", f"{S}/cancel"): (OBS_BODY, _cellbody(order_id="nosuch-order")),
    ("POST", f"{S}/gate/decide"): (OBS_BODY, _cellbody(order_id="nosuch-order", approve=False)),
    ("POST", f"{S}/roe/change"): (OBS_BODY, _cellbody(target_cell="blue", flag="nosuch_flag", value=False)),
    ("POST", f"{S}/recovery/{{cell}}/{{asset}}"): (OBS_PATH, _fixed({"via": "nosuch"})),
    ("POST", f"{S}/ssn/{{cell}}/request"): (
        OBS_PATH, _fixed({"intent": "custody", "target": "nosuch-target", "regime": "leo"})),
    ("POST", f"{S}/ssn/{{cell}}/cancel"): (OBS_PATH, _fixed({"request_id": "nosuch-request"})),
    ("POST", f"{S}/aar/playback/start"): (PLAYBACK, _fixed({"viewpoint": "blue"})),
    ("POST", f"{S}/aar/playback/viewpoint"): (PLAYBACK, _fixed({"viewpoint": "blue"})),
    ("POST", f"{S}/aar/playback/advance"): (PLAYBACK, _fixed({"dt_s": 0})),
    ("POST", f"{S}/aar/playback/speed"): (PLAYBACK, _fixed({"speed": 1.0})),
}

# The playback 403 sets for the probe order none, blue, red, observer, white on a fresh session.
PLAYBACK_REFUSED_SEATS = {
    f"{S}/aar/playback/start": {None, "red", "observer"},       # blue starts its own viewpoint
    f"{S}/aar/playback/viewpoint": {None, "red", "observer"},   # blue switches to its own
    f"{S}/aar/playback/advance": {None, "blue", "red", "observer"},
    f"{S}/aar/playback/speed": {None, "blue", "red", "observer"},
}

# Observed on the unmodified code, route by route, for seats (none, blue, red, observer, white).
# None in a cell means "not applicable" (an observer-path route cannot be called without a seat).
# A 200 for a player seat on an order, preview, gate, ROE, recovery or SSN route means the request
# passed the server's seat rule and the session layer answered (often an Ack with ``ok: false``);
# the session layer's own role checks are not this pin's subject. The 422s show which check answers
# first: the White guard runs before body validation (403 for a malformed body), but the Observer
# and creation checks sit in the handler body, after it (422 when the body has no ``cell``).
EXPECTED_STATUS: dict[tuple[str, str], tuple] = {
    ("POST", "/api/sessions"): (200, 403, 403, 403, 200),  # no seat creates a session (IP-1072's deliberate asymmetry; see BL-0438)
    ("POST", "/api/sessions/draft"): (200, 403, 403, 403, 200),
    ("POST", "/api/sessions/load_save"): (403, 403, 403, 403, 400),  # White with an unusable save: 400 (IP-1102)
    ("POST", f"{S}/observer/view"): (403, 403, 403, 403, 422),
    ("POST", f"{S}/roles/assign"): (403, 403, 403, 403, 422),
    ("POST", f"{S}/save_vignette"): (403, 403, 403, 403, 422),
    ("POST", f"{S}/clock"): (403, 403, 403, 403, 422),
    ("POST", f"{S}/param"): (403, 403, 403, 403, 422),
    ("POST", f"{S}/start"): (403, 403, 403, 403, 200),
    ("POST", f"{S}/step"): (403, 403, 403, 403, 422),
    ("POST", f"{S}/advance"): (403, 403, 403, 403, 422),
    ("POST", f"{S}/rewind"): (403, 403, 403, 403, 422),
    ("POST", f"{S}/undo"): (403, 403, 403, 403, 400),
    ("POST", f"{S}/inject"): (403, 403, 403, 403, 422),
    ("POST", f"{S}/force/tle"): (403, 403, 403, 403, 422),
    ("POST", f"{S}/force/bulk_import"): (403, 403, 403, 403, 422),
    ("POST", f"{S}/force/ground"): (403, 403, 403, 403, 422),
    ("PUT", f"{S}/creator/state"): (403, 403, 403, 403, 422),
    ("PATCH", f"{S}/creator/asset/{{asset_id}}"): (403, 403, 403, 403, 422),
    ("DELETE", f"{S}/creator/asset/{{asset_id}}"): (403, 403, 403, 403, 200),  # not a draft: the session layer answers in the Ack
    ("POST", f"{S}/creator/seats"): (403, 403, 403, 403, 422),
    ("POST", f"{S}/red_step"): (403, 403, 403, 403, 200),
    ("POST", f"{S}/injects/{{handle}}/cancel"): (403, 403, 403, 403, 400),  # unknown handle
    ("POST", f"{S}/injects/{{handle}}/edit"): (403, 403, 403, 403, 400),  # unknown handle
    ("POST", f"{S}/order"): (422, 200, 200, 403, 200),
    ("POST", f"{S}/order/validate"): (422, 200, 200, 403, 200),
    ("POST", f"{S}/preview/consequence"): (422, 200, 200, 403, 200),
    ("POST", f"{S}/maneuver/compute"): (422, 200, 200, 403, 200),
    ("POST", f"{S}/jam/compute"): (422, 200, 200, 403, 200),
    ("POST", f"{S}/engage/compute"): (422, 200, 200, 403, 200),
    ("POST", f"{S}/cyber/compute"): (422, 200, 200, 403, 200),
    ("POST", f"{S}/sigint/compute"): (422, 200, 200, 403, 200),
    ("POST", f"{S}/cancel"): (422, 200, 200, 403, 200),
    ("POST", f"{S}/gate/decide"): (422, 200, 200, 403, 200),
    ("POST", f"{S}/roe/change"): (422, 200, 200, 403, 200),
    ("POST", f"{S}/recovery/{{cell}}/{{asset}}"): (None, 200, 200, 403, 200),
    ("POST", f"{S}/ssn/{{cell}}/request"): (None, 200, 200, 403, 200),
    ("POST", f"{S}/ssn/{{cell}}/cancel"): (None, 200, 200, 403, 200),
    ("POST", f"{S}/aar/playback/start"): (403, 200, 403, 403, 200),
    ("POST", f"{S}/aar/playback/viewpoint"): (403, 200, 403, 403, 200),
    ("POST", f"{S}/aar/playback/advance"): (403, 403, 403, 403, 404),  # White: no playback yet on this session
    ("POST", f"{S}/aar/playback/speed"): (403, 403, 403, 403, 200),
}


def _fill(path: str, sid: str, seat: str | None) -> str:
    return (path.replace("{sid}", sid).replace("{cell}", seat or "")
            .replace("{asset_id}", "nosuch-asset").replace("{asset}", "nosuch-asset")
            .replace("{handle}", "nosuch-handle"))


def _send(client: TestClient, method: str, url: str, body):
    if body is None:
        return client.request(method, url)
    return client.request(method, url, json=body)


def _detail(r) -> str | None:
    if not r.headers.get("content-type", "").startswith("application/json"):
        return None
    body = r.json()
    detail = body.get("detail") if isinstance(body, dict) else None
    return detail if isinstance(detail, str) else None


def probe_route(client: TestClient, method: str, path: str) -> list:
    """The (status, detail) of each seat's request against a fresh session, in seat order."""
    policy, body_for = SEAT_POLICY[(method, path)]
    sid = client.post("/api/sessions?cell=white", json={"vignette_id": VIGNETTE, "seed": 1}).json()["session"]
    out = []
    for seat in SEATS:
        if policy == OBS_PATH and seat is None:
            out.append(None)
            continue
        url = _fill(path, sid, seat)
        if policy not in (OBS_BODY, OBS_PATH) and seat is not None:
            url += f"?cell={seat}"
        r = _send(client, method, url, body_for(seat) if body_for else None)
        out.append((r.status_code, _detail(r)))
    return out


@pytest.fixture(scope="module")
def seat_matrix(app) -> dict:
    client = TestClient(app, raise_server_exceptions=False)
    return {key: probe_route(client, *key) for key in SEAT_POLICY}


@pytest.mark.verifies("FR-4310", "FR-4320", "FR-6510", "FR-7340")
def test_p4_every_mutating_route_has_a_seat_policy(app):
    live = {(m, r.path) for r in _api_routes(app) if _mutating(r) for m in r.methods}
    assert len(live) == 42
    assert live - SEAT_POLICY.keys() == set(), "a new mutating route needs a seat policy entry"
    assert SEAT_POLICY.keys() - live == set(), "a seat policy entry names a route that is gone"


@pytest.mark.verifies("FR-4310", "FR-4320", "FR-6510", "FR-7340")
def test_p4_403_exactly_where_the_policy_says(seat_matrix):
    problems = []
    for (method, path), results in seat_matrix.items():
        policy = SEAT_POLICY[(method, path)][0]
        refused = PLAYBACK_REFUSED_SEATS[path] if policy == PLAYBACK else REFUSED_BY_POLICY[policy]
        for seat, res in zip(SEATS, results):
            if res is None:
                continue
            status, detail = res
            if (status == 403) != (seat in refused):
                problems.append(f"{method} {path} seat={seat}: {status} {detail!r}")
            elif status == 403 and not (detail or "").startswith(WORDING[policy]):
                problems.append(f"{method} {path} seat={seat}: 403 with {detail!r}")
    assert not problems, "\n".join(problems)


@pytest.mark.verifies("FR-4310", "FR-4320", "FR-6510", "FR-7340")
def test_p4_status_of_every_seat_on_every_mutating_route(seat_matrix):
    observed = {k: tuple(None if r is None else r[0] for r in v) for k, v in seat_matrix.items()}
    diffs = [f"{m} {p}: expected {EXPECTED_STATUS.get((m, p))}, got {observed[(m, p)]}"
             for (m, p) in SEAT_POLICY if EXPECTED_STATUS.get((m, p)) != observed[(m, p)]]
    assert not diffs, "\n".join(diffs)


@pytest.mark.verifies("FR-4620", "FR-3510", "FR-3520", "FR-7340")
def test_p4_the_seat_checked_reads(app):
    """The three reads with an in-body seat rule. ``controller_view`` is White-only; a
    seat-specific ``roles/scope`` needs a console seat of white, blue or red (422 first for a bad
    operator-seat charset), while the static table needs none; ``aar/playback/state`` follows
    ``FR-7340`` (Observer may read; no playback yet is a 404 once the seat passes)."""
    c = TestClient(app, raise_server_exceptions=False)
    sid = c.post("/api/sessions?cell=white", json={"vignette_id": VIGNETTE, "seed": 1}).json()["session"]

    def statuses(url: str) -> tuple:
        return tuple(c.get(url + ("" if s is None else ("&" if "?" in url else "?") + f"cell={s}")).status_code
                     for s in SEATS)

    assert statuses(f"/api/sessions/{sid}/controller_view") == (403, 403, 403, 403, 200)
    assert statuses(f"/api/sessions/{sid}/roles/scope?seat=op-1") == (403, 200, 200, 403, 200)
    assert statuses(f"/api/sessions/{sid}/roles/scope?seat=bad!seat") == (422, 422, 422, 422, 422)
    assert statuses(f"/api/sessions/{sid}/roles/scope") == (200, 200, 200, 200, 200)
    assert statuses(f"/api/sessions/{sid}/aar/playback/state") == (403, 403, 403, 404, 404)


def _dummy(annotation: object) -> str:
    text = _fmt(annotation)
    if text.startswith("int"):
        return "0"
    if text.startswith("float"):
        return "1.0"
    return "x"


# BL-0436 (whole-release review L-1; refactor plan §9.3.6 F6): `GET /brief/{cell}` has no
# `_require(sid)`, so an unknown session is a 500. The package that fixes BL-0436 removes this entry.
UNKNOWN_SESSION_EXCEPTIONS = {("GET", "/api/sessions/{sid}/brief/{cell}"): 500}


@pytest.mark.verifies("FR-4310", "FR-4320", "FR-6510", "FR-7340", "NFR-1600")
def test_p4_an_unknown_session_is_404_before_any_seat_check(app):
    """Every ``{sid}`` route, its required parameters supplied, named with a refused seat (blue in
    the query, observer in the body and path): the session check answers first."""
    c = TestClient(app, raise_server_exceptions=False)
    problems, checked = [], 0
    for r in _api_routes(app):
        if "{sid}" not in r.path:
            continue
        (method,) = r.methods
        url = (r.path.replace("{sid}", "sess-nosuch").replace("{cell}", "observer")
               .replace("{asset_id}", "x").replace("{asset}", "x").replace("{handle}", "x")
               .replace("{param}", "x"))
        query = {f.alias: _dummy(f.field_info.annotation)
                 for f in r.dependant.query_params if f.field_info.is_required()}
        query["cell"] = "blue"
        body = {"cell": "observer"} if r.dependant.body_params else None
        resp = c.request(method, url, params=query, json=body)
        want = UNKNOWN_SESSION_EXCEPTIONS.get((method, r.path), 404)
        checked += 1
        if resp.status_code != want:
            problems.append(f"{method} {r.path}: {resp.status_code}, expected {want}")
    assert checked == 84    # 92 less the 8 routes without a session in the path
    assert not problems, "\n".join(problems)


@pytest.mark.verifies("NFR-2800", "FR-4320")
def test_p4_each_app_keeps_the_session_it_was_given():
    """Every closure must capture the ``api`` passed in (refactor plan §9.3.6 risk 1): two apps on
    two sessions never see each other's sessions, and ``app.state.api`` is that object."""
    a_api, b_api = InProcessSession(), InProcessSession()
    a, b = create_app(a_api), create_app(b_api)
    assert a.state.api is a_api and b.state.api is b_api
    ca, cb = TestClient(a), TestClient(b)
    sid = ca.post("/api/sessions?cell=white", json={"vignette_id": VIGNETTE, "seed": 1}).json()["session"]
    assert ca.get(f"/api/sessions/{sid}/clock").status_code == 200
    assert cb.get(f"/api/sessions/{sid}/clock").status_code == 404
    assert ca.post(f"/api/sessions/{sid}/start?cell=blue").status_code == 403
    assert cb.post(f"/api/sessions/{sid}/start?cell=white").status_code == 404
    assert cb.get("/api/sessions").json() == []
    assert isinstance(module_app, FastAPI) and isinstance(module_app.state.api, InProcessSession)
    assert create_app().state.api is not module_app.state.api


# == P5: the import surface ==========================================================================
# What the ui_web package imports from the rest of spacesim, function-local imports included. The
# engine and content imports break the layering GDS-03 and GDS-09 §1 describe (refactor plan §9.3.6
# F2, F3; BL-0460): a package that resolves BL-0460 updates this set. Moves only relocate them.
UI_WEB_IMPORTS = {
    ("spacesim.config", "load_server_config"),
    ("spacesim.content.ground_sites", "load_ground_sites"),         # F3, BL-0460
    ("spacesim.content.vignette", "VignetteValidationError"),       # F3, BL-0460
    ("spacesim.content.vignette", "load_vignette"),                 # F3, BL-0460
    ("spacesim.engine.orders", "Order"),                            # F2, BL-0460
    ("spacesim.session", "ephemeris"),
    ("spacesim.session.aar", "PlaybackSession"),
    ("spacesim.session.aar", "export_csv"),
    ("spacesim.session.api", "Ack"),
    ("spacesim.session.api", "CellView"),
    ("spacesim.session.api", "OrderAck"),
    ("spacesim.session.inprocess", "InProcessSession"),
    ("spacesim.session.inprocess", "PLAYBACK_REFUSED"),
    ("spacesim.session.inprocess", "PlaybackSeatRefused"),
    ("spacesim.session.inprocess", "playback_seat_decision"),
    ("spacesim.session.scene", "SceneView"),
}


def ui_web_imports() -> tuple[set[tuple[str, str]], set[str]]:
    """(external spacesim imports, ui_web modules that import spacesim.ui_web.server)."""
    external, importers_of_server = set(), set()
    for f in sorted(UI_WEB_DIR.rglob("*.py")):
        rel = f.relative_to(UI_WEB_DIR.parent.parent).with_suffix("")
        package = list(rel.parts[:-1])          # the module's package (an __init__ is its own)
        for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom):
                base = node.module or ""
                if node.level:
                    base = ".".join(package[: len(package) - node.level + 1] + ([base] if base else []))
                names = [(base, a.name) for a in node.names]
            elif isinstance(node, ast.Import):
                names = [(a.name, "") for a in node.names]
            else:
                continue
            for mod, name in names:
                if mod == "spacesim.ui_web.server" or (mod == "spacesim.ui_web" and name == "server"):
                    importers_of_server.add(str(rel))
                if mod.startswith("spacesim") and not mod.startswith("spacesim.ui_web"):
                    external.add((mod, name))
    return external, importers_of_server


@pytest.mark.verifies("NFR-2800")
def test_p5_ui_web_import_surface():
    external, importers = ui_web_imports()
    assert external == UI_WEB_IMPORTS
    assert importers == set(), "no ui_web module may import spacesim.ui_web.server (§9.3.3 rule 7)"
