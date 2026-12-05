"""Seat and session guards for the FastAPI server (refactor A6, ``server.py`` move 3).

The eight closures ``create_app`` defined over its ``api``: ``_require`` (unknown session, 404),
``_reject_observer`` and ``_require_white`` (seat refusals, 403), the four route dependencies
``_finite_json_guard``, ``_finite_json_guard_open``, ``_inject_finite_guard`` and
``_playback_finite_guard`` (404, then 403, then 400 for a non-finite body), and
``_refuse_player_seat_on_create``. ``make_guards(api)`` defines them, verbatim, over the ``api`` it is
given and returns them in a ``Guards``; one call per app, so every route of an app shares the same
guard objects and each app keeps its own session registry. The functions keep their ``__name__``
(the route-table pin and ``test_white_control_nonfinite.py`` read it) and their signatures (the
dependencies' parameters are OpenAPI parameters). These are rejection rules on a client-asserted
seat, not authentication (CLAUDE.md trust model). It imports nothing from ``spacesim.ui_web`` except
``validation``.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from fastapi import HTTPException, Request

from spacesim.session.aar import PlaybackSession
from spacesim.session.inprocess import InProcessSession, playback_seat_decision
from spacesim.ui_web.validation import _body_refusal, _refuse_nonfinite


@dataclass(frozen=True)
class Guards:
    """The guard closures of one app; fields drop the leading underscore of the function names."""

    require: Callable[..., Any]
    reject_observer: Callable[..., Any]
    require_white: Callable[..., Any]
    finite_json_guard: Callable[..., Any]
    finite_json_guard_open: Callable[..., Any]
    inject_finite_guard: Callable[..., Any]
    playback_finite_guard: Callable[..., Any]
    refuse_player_seat_on_create: Callable[..., Any]


def make_guards(api: InProcessSession) -> Guards:
    def _require(sid: str) -> None:
        if sid not in api._sessions:
            raise HTTPException(status_code=404, detail=f"unknown session {sid}")

    def _reject_observer(cell: str | None) -> None:
        """IP-1130 — structural rejection at the server boundary, independent of what the UI
        offers: any request whose caller identifies itself as the Observer seat is refused before
        it reaches SessionManager, whether or not that request came through the UI at all (FS-113
        Security Considerations). Matches this repository's documented client-side-trust LAN model
        (CLAUDE.md) — the caller asserts its own seat, the same way every cell/order carries its
        own ``cell`` today; this adds no new authentication, only a new rejection rule."""
        if cell == "observer":
            raise HTTPException(status_code=403, detail="the Observer seat is read-only")

    def _require_white(cell: str | None) -> None:
        """IP-1068 (FR-4310/FR-4320) — White Cell controls are refused unless the request names
        the ``white`` seat (Blue, Red, Observer, or no seat at all). Same client-asserted-seat trust
        level as ``_reject_observer`` — a structural rejection, not authentication."""
        if cell != "white":
            raise HTTPException(status_code=403,
                                detail="White Cell control: refused unless the request names the white seat")

    async def _finite_json_guard(request: Request, sid: str | None = None,
                                 cell: str | None = None) -> None:
        """IP-1082 — dependency on every White control route (pinned by a route-table test): the
        session (404) and the seat rule (403, FR-4310) answer first, then a non-finite number
        anywhere in the JSON body is a 400 with a reason (never a 500 or a poisoned clock)."""
        if sid is not None:
            _require(sid)
        _require_white(cell)
        await _refuse_nonfinite(request)

    async def _finite_json_guard_open(request: Request, sid: str | None = None) -> None:
        """IP-1082 (F1) — the same non-finite check for every other mutating route (orders, compute
        previews, SSN, recovery, gate/ROE, session creation): not White-only, so the route keeps its
        own seat rule; 404 for an unknown session first, then a 400 naming the non-finite field."""
        if sid is not None:
            _require(sid)
        await _refuse_nonfinite(request)

    async def _inject_finite_guard(request: Request, sid: str, cell: str | None = None) -> None:
        """IP-1082 (F1) — pending-inject cancel/edit: White-only with this family's own 403 wording
        (``only White Cell may ...``), kept; then the shared check."""
        _require(sid)
        if cell != "white":
            verb = "cancel" if request.url.path.endswith("/cancel") else "edit"
            raise HTTPException(status_code=403, detail=f"only White Cell may {verb} an inject")
        await _refuse_nonfinite(request)

    async def _playback_finite_guard(request: Request, sid: str, cell: str | None = None) -> None:
        """IP-1082 (FR-7330) — the same check for the AAR playback value routes, plus the speed range
        ``|speed| <= PlaybackSession.MAX_SPEED``. Those routes are not White-only, so the seat rule is
        IP-1077's own: a seat it refuses still gets its 403 first."""
        _require(sid)
        why = await _body_refusal(request)
        if why is None:
            raw = await request.body()
            body = json.loads(raw) if raw else None
            sp = body.get("speed") if isinstance(body, dict) else None
            if isinstance(sp, (int, float)) and abs(sp) > PlaybackSession.MAX_SPEED:
                why = (f"body.speed: {sp!r} is outside the playback speed range "
                       f"[-{PlaybackSession.MAX_SPEED:g}, {PlaybackSession.MAX_SPEED:g}]")
        if why:
            action = request.url.path.rsplit("/", 1)[-1]
            raw = await request.body()
            try:
                body = json.loads(raw)
            except ValueError:
                body = None
            requested = body.get("viewpoint") if isinstance(body, dict) else None
            seat = playback_seat_decision(cell, action, requested, api._playback_current(sid))
            if seat:
                raise HTTPException(status_code=403, detail=seat)
            raise HTTPException(status_code=400, detail=why)

    def _refuse_player_seat_on_create(cell: str | None) -> None:
        """IP-1072 (FR-4320 as extended) — creating a session or a Vignette Creator draft is refused
        when the request *names* a player seat (blue/red/observer). Unlike ``_require_white`` an
        absent seat is allowed: creation precedes seat selection in the hot-seat flow and in the
        documented curl recipes/tools, and the requirement speaks of a request that names a
        non-White seat. The asymmetry is deliberate. Same client-asserted-seat trust level."""
        if cell in ("blue", "red", "observer"):
            raise HTTPException(status_code=403,
                                detail="White Cell control: sessions are created by the white seat, not "
                                       f"the {cell} seat")

    return Guards(
        require=_require,
        reject_observer=_reject_observer,
        require_white=_require_white,
        finite_json_guard=_finite_json_guard,
        finite_json_guard_open=_finite_json_guard_open,
        inject_finite_guard=_inject_finite_guard,
        playback_finite_guard=_playback_finite_guard,
        refuse_player_seat_on_create=_refuse_player_seat_on_create,
    )
