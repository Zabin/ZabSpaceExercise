"""IP-1095 (BL-0457) — a time target or undo count too large for a float is refused like any other
out-of-span value (NFR-1600, FR-4330): HTTP 400 with the existing reason, nothing changed, never a 500.

JSON keeps a 309-digit integer as a Python ``int`` and the pydantic ``int`` fields accept it; before
the fix ``math.isfinite`` raised ``OverflowError`` on it inside ``SessionManager._require_finite``.
"""

from __future__ import annotations

import math

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient

from spacesim.session.manager import SessionManager
from spacesim.ui_web.server import create_app

W = {"cell": "white"}
JSON = {"content-type": "application/json"}
HUGE = 10**400


def _client():
    app = create_app()
    return TestClient(app, raise_server_exceptions=False), app


def _started(c):
    sid = c.post("/api/sessions", json={"vignette_id": "leo-isr-denial", "seed": 1}).json()["session"]
    assert c.post(f"/api/sessions/{sid}/start", params=W).status_code == 200
    assert c.post(f"/api/sessions/{sid}/clock", json={"running": False}, params=W).status_code == 200
    return sid


def _mgr(app, sid) -> SessionManager:
    return app.state.api._sessions[sid]


def _state(mgr):
    return (mgr.sim.clock.now, mgr._clock_running, mgr._rate, mgr._wall_anchor, mgr._sim_anchor,
            len(mgr.sim.eventlog.entries))


def _with_entries(c, app, sid):
    """Log at least one entry (a White inject) so ``undo`` has something to drop."""
    mgr = _mgr(app, sid)
    r = c.post(f"/api/sessions/{sid}/inject", params=W,
               json={"inject": {"effects": [{"type": "message", "to": ["blue"], "text": "x"}]}})
    assert r.status_code == 200, r.text
    assert mgr.sim.eventlog.entries
    return mgr


CASES = [("advance", "t", HUGE, "exercise span"), ("advance", "t", -HUGE, "earlier than now"),
         ("rewind", "t", HUGE, "exercise span"), ("rewind", "t", -HUGE, "exercise span"),
         ("undo", "n", -HUGE, "at least 1"), ("undo", "n", HUGE, "nothing to undo")]


@pytest.mark.verifies("NFR-1600", "FR-4330")
@pytest.mark.parametrize("route,field,value,reason", CASES,
                         ids=[f"{r}-{'pos' if v > 0 else 'neg'}" for r, _f, v, _m in CASES])
def test_a_huge_integer_on_a_white_time_route_is_a_400_and_changes_nothing(route, field, value, reason):
    c, app = _client()
    sid = _started(c)
    mgr = _mgr(app, sid)
    assert not mgr.sim.eventlog.entries          # "nothing to undo" needs an empty log
    before = _state(mgr)
    r = c.post(f"/api/sessions/{sid}/{route}", content=f'{{"{field}": {value}}}', headers=JSON, params=W)
    assert r.status_code == 400, (r.status_code, r.text[:200])
    assert reason in str(r.json()["detail"])
    assert _state(mgr) == before
    assert c.get(f"/api/sessions/{sid}/clock").status_code == 200


@pytest.mark.verifies("NFR-1600", "FR-4330")
@pytest.mark.parametrize("method,value", [("advance_to", HUGE), ("advance_to", -HUGE),
                                          ("rewind_to", HUGE), ("rewind_to", -HUGE),
                                          ("undo_last", -HUGE), ("undo_last", HUGE)],
                         ids=lambda v: ("pos" if v > 0 else "neg") if isinstance(v, int) else v)
def test_the_manager_raises_valueerror_not_overflowerror_for_a_huge_integer(method, value):
    c, app = _client()
    mgr = _mgr(app, _started(c))
    before = _state(mgr)
    with pytest.raises(ValueError):
        getattr(mgr, method)(value)
    assert _state(mgr) == before


@pytest.mark.verifies("NFR-1600", "FR-4330")
def test_set_clock_refuses_a_huge_integer_rate_when_running():
    c, app = _client()
    mgr = _mgr(app, _started(c))
    before = _state(mgr)
    with pytest.raises(ValueError, match="clock rate"):
        mgr.set_clock(True, HUGE)
    assert _state(mgr) == before


@pytest.mark.verifies("NFR-1600", "FR-4330")
def test_a_huge_undo_count_with_entries_undoes_everything_like_any_count_above_the_log():
    """No new limit: the count rule is unchanged, so a huge count behaves like ``len + 1``."""
    c, app = _client()
    a = _with_entries(c, app, _started(c))
    b = _with_entries(c, app, _started(c))
    a.undo_last(HUGE)
    b.undo_last(len(b.sim.eventlog.entries) + 1)
    assert a.sim.clock.now == b.sim.clock.now == a.ctx.start_epoch
    assert not a.sim.eventlog.entries and not b.sim.eventlog.entries


@pytest.mark.verifies("NFR-1600", "FR-4330")
@pytest.mark.parametrize("value", [True, False, "1", None, math.nan, math.inf, -math.inf])
def test_require_finite_still_refuses_what_it_refused_with_the_same_message(value):
    with pytest.raises(ValueError, match=r"^advance target must be a finite number \(got .*\); "
                                         r"state and clock unchanged$"):
        SessionManager._require_finite("advance target", value)


@pytest.mark.verifies("NFR-1600", "FR-4330")
@pytest.mark.parametrize("value", [0, 1, -1, 10**30, HUGE, -HUGE, 0.0, 1.5, -2.5, 1e308],
                         ids=["0", "1", "-1", "1e30-int", "huge", "-huge", "0.0", "1.5", "-2.5", "1e308"])
def test_require_finite_accepts_every_int_and_every_finite_float(value):
    SessionManager._require_finite("advance target", value)
