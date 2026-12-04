"""SessionManager — the authoritative owner of a running exercise.

Wires the deterministic Simulation to the OrderSystem and BusSystem, loads a vignette into a
WorldState, controls time (step / rewind / undo via the engine's replay primitive), applies
injects through the event loop (so they are logged and replay-safe), and evaluates objectives.
Players send *intents*; the manager validates and mutates state — never the other way round.
"""

from __future__ import annotations

import math
import threading
import time as _time
from typing import Literal

from spacesim.content.vignette import Vignette, build_world, evaluate_objectives
from spacesim.engine import telemetry
from spacesim.engine.access import COMMAND_UPLINK, TELEMETRY_DOWNLINK, AccessProvider
from spacesim.engine.bus import enter_safe_mode, exit_safe_mode
from spacesim.engine.buscommands import BUS_VERBS, PAYLOAD_VERBS
from spacesim.engine.busmodel import BusSystem
from spacesim.engine.custody import Track
from spacesim.engine.entities import Asset
from spacesim.engine.orbit import OrbitState
from spacesim.engine.orders import Order, OrderSystem, scene_from_world
from spacesim.engine.recovery import RecoverySystem
from spacesim.engine.simulation import Simulation
from spacesim.engine.ssn import SSNRequest, SSNSystem
from spacesim.engine.world import WorldState
from spacesim.session.api import OrderAck
from spacesim.session.cells import CellController
from spacesim.session.scene import build_scene

BUS_TICK_PERIOD_S = 300.0

# IP-1160 (FR-3510/FR-3520, ADS-3500 §3) — which operator role a bus/payload/defense verb belongs to.
# There is no third "defense" scope: every verb is `bus` or `payload`. `BUS_VERBS`/`PAYLOAD_VERBS`
# are imported, not copied; the eight `DEFENSE_VERBS` members are each named once (six bus, two
# payload). The partition against `COMMAND_VERBS` is pinned by a test, not an import-time assert.
ROLE_SCOPE_BY_VERB: dict[str, str] = {
    **{v: "bus" for v in BUS_VERBS},
    **{v: "bus" for v in ("def.frequency_hop", "def.patch_cyber", "def.set_threat_warning",
                          "def.maneuver_evade", "def.escort_posture", "def.disperse")},
    **{v: "payload" for v in PAYLOAD_VERBS},
    **{v: "payload" for v in ("def.harden", "def.set_deception_mode")},
}

# IP-1063 (BL-0129/BL-0188) — the inject effect types `SessionManager._apply_inject_effects`
# dispatches. Extend this (and `_INJECT_REQUIRED_KEYS`) alongside that dispatch: an effect type
# missing here is rejected at the White boundary and skipped in the handler.
INJECT_EFFECT_TYPES = frozenset({
    "message", "reveal_asset", "political_consequence", "patch_cyber_vuln", "gs_outage",
    "space_weather", "conjunction_warning", "spawn_debris",
    "anomaly", "sensor_outage", "forced_custody_loss", "scripted_manoeuvre",   # FR-4430
})
_INJECT_REQUIRED_KEYS = {
    "reveal_asset": ("to", "target"),
    "patch_cyber_vuln": ("target",),
    "gs_outage": ("target",),
    "anomaly": ("target",),
    "sensor_outage": ("target",),
    "forced_custody_loss": ("cell", "target"),
    "scripted_manoeuvre": ("target", "mode"),
}
_MANEUVER_MODES = frozenset({"eci", "lvlh", "finite_burn", "target_coe", "hohmann", "plane_change"})


def _inject_effect_problem(world: WorldState, eff, check_targets: bool, prop=None) -> str | None:
    """One effect's problem (or ``None``). Pure: reads ``world``, mutates nothing, draws no RNG."""
    if not isinstance(eff, dict):
        return "effect is not an object"
    kind = eff.get("type")
    if not isinstance(kind, str) or kind not in INJECT_EFFECT_TYPES:
        return f"unknown effect type {kind!r}"
    missing = [k for k in _INJECT_REQUIRED_KEYS.get(kind, ()) if eff.get(k) in (None, "")]
    if missing:
        return f"{kind} is missing {', '.join(missing)}"
    if kind == "space_weather" and "index_series" in eff:
        # IP-1230 (ADR-0039 decision 6) — the same shared validator vignette load uses.
        from spacesim.engine.perturbations import index_series_problems
        found = index_series_problems(eff["index_series"], "offset_s", time_required=False)
        if found:
            return f"space_weather index_series: {found[0]}"
    if kind == "anomaly" and eff.get("subsystem") not in ("bus", "telemetry"):
        return f"anomaly subsystem must be 'bus' or 'telemetry', got {eff.get('subsystem')!r}"
    if kind == "forced_custody_loss":
        if eff["cell"] not in ("blue", "red"):
            return f"forced_custody_loss cell must be 'blue' or 'red', got {eff['cell']!r}"
        if "degrade_to" in eff:
            try:
                float(eff["degrade_to"])
            except (TypeError, ValueError):
                return f"forced_custody_loss degrade_to is not a number: {eff['degrade_to']!r}"
    if kind == "scripted_manoeuvre":
        if eff["mode"] not in _MANEUVER_MODES:
            return f"scripted_manoeuvre mode {eff['mode']!r} is not one of {sorted(_MANEUVER_MODES)}"
        if not isinstance(eff.get("params", {}), dict):
            return "scripted_manoeuvre params must be an object"
    if not check_targets:
        return None
    # FR-4430 Precondition — "the targeted Asset/Sensor/Track exists in the current WorldState".
    tgt = eff.get("target")
    if kind == "anomaly":
        asset = world.assets.get(tgt)
        if asset is None:
            return f"anomaly target {tgt!r} does not exist"
        if asset.bus_state is None:
            return (f"anomaly target {tgt!r} has no bus (no bus_state), so a "
                    f"{eff['subsystem']} anomaly cannot land on it")
    elif kind == "sensor_outage":
        if tgt not in world.sensors:
            return f"sensor_outage target {tgt!r} is not a sensor"
    elif kind == "forced_custody_loss":
        if world.track_for(eff["cell"], tgt) is None:
            return f"forced_custody_loss: {eff['cell']} holds no track on {tgt!r}"
    elif kind == "scripted_manoeuvre":
        asset = world.assets.get(tgt)
        if asset is None or asset.orbit is None:
            return f"scripted_manoeuvre target {tgt!r} does not exist or has no orbit"
        from spacesim.engine.maneuver import compute_maneuver
        try:
            compute_maneuver(asset.orbit, eff["mode"], eff.get("params", {}), world.now, prop)
        except (ValueError, KeyError, TypeError) as exc:
            return f"scripted_manoeuvre params rejected: {exc}"
    return None


def validate_inject_effects(world: WorldState, effects, *, check_targets: bool, prop=None) -> list[str]:
    """IP-1063 (BL-0129/BL-0188) — every problem with an inject's effect list, one string per
    invalid effect (``"#i type: reason"``); ``[]`` means valid. Pure — safe to call inside the
    deterministic handler under replay. ``check_targets`` adds FR-4430's target Precondition for
    the four FR-4430 effect types (an `anomaly` needs a target *with a bus*); the eight earlier
    types are checked structurally only (their missing-target posture is unchanged)."""
    if not isinstance(effects, list):
        return ["effects must be a list"]
    problems = []
    for i, eff in enumerate(effects):
        p = _inject_effect_problem(world, eff, check_targets, prop)
        if p is not None:
            kind = eff.get("type") if isinstance(eff, dict) else None
            problems.append(f"#{i} {kind}: {p}")
    return problems


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _row_problem(key: str, r: dict) -> str | None:
    """IP-1103 (Design Decision 1) — why one ``pending``/``orders``/``ssn_requests`` row is unusable,
    or None. ``orders`` and ``ssn_requests`` rows are built into the same model ``from_state`` builds
    (so the check cannot drift from the loader), then type-checked, since the models are plain
    dataclasses that accept any value."""
    if key == "pending":
        if not _is_int(r["t"]):
            return "'t' must be an integer"
        if not isinstance(r["kind"], str) or not r["kind"]:
            return "'kind' must be a non-empty string"
        if r.get("payload") is not None and not isinstance(r["payload"], dict):
            return "'payload' must be an object"
        return None
    try:
        obj = Order(**r) if key == "orders" else SSNRequest(**r)
    except TypeError as exc:
        return str(exc)
    def strs(*names):
        return next((n for n in names if not isinstance(getattr(obj, n), str)), None)
    if key == "orders":
        bad = strs("cell", "actor", "action", "status", "id")
        if bad:
            return f"'{bad}' must be a string"
        if obj.cell not in ("blue", "red"):
            return "'cell' must be 'blue' or 'red'"
        if obj.target is not None and not isinstance(obj.target, str):
            return "'target' must be a string or null"
        if not isinstance(obj.params, dict):
            return "'params' must be an object"
        if not _is_int(obj.issued_at):
            return "'issued_at' must be an integer"
        return None
    bad = strs("id", "cell", "intent", "target", "regime", "priority", "state")
    if bad:
        return f"'{bad}' must be a string"
    if obj.cell not in ("blue", "red"):
        return "'cell' must be 'blue' or 'red'"
    for n in ("collect_at", "product_at"):
        v = getattr(obj, n)
        if v is not None and not _is_int(v):
            return f"'{n}' must be an integer or null"
    return None


SUPPORTED_SAVE_FORMATS = (2,)   # IP-1094 — single source for the validate_save format gate (legacy = key absent)
SAVE_FORMAT = 2   # IP-1101 — absent (legacy) saves reload their vignette by id


class SessionManager:
    # IP-1081 (NFR-3710) — a loaded save's event-log size cap (audit Jun 2026 §D7); the
    # constant's home, aliased on ``InProcessSession``.
    MAX_EVENTLOG_REPLAY_ENTRIES = 100_000
    # IP-1082 (NFR-1600, FR-4330; Design Decision 3) — the highest real-time clock multiplier
    # ``set_clock`` accepts: headroom over the 600x NFR-1100 names.
    MAX_CLOCK_RATE = 10_000

    def __init__(
        self, vignette: Vignette, overrides: dict | None = None, seed: int = 0,
        classification: str | None = None,
    ) -> None:
        self.vignette = vignette
        # IP-1120 — resolved once, here, so the UI-facing read path and every export path
        # (aar.export_csv, save_state) read this single value, never re-deriving it independently.
        self.classification = classification or vignette.classification
        # IP-1151 (FR-4210) — seat -> {asset_or_constellation, role} bindings, set by White Cell at
        # session setup. Not itself gameplay/exercise state (no engine/WorldState involvement) —
        # a pre-start staffing concern only, per FS-115's own Scope boundary.
        self.role_assignments: dict[str, dict] = {}
        # IP-1174 (FR-5160) — cell -> declared seat-id list, set by White Cell during Creator
        # authoring. Same placement rationale as role_assignments above: UI-setup state, not
        # exercise state.
        self.seats_declared: dict[str, list[str]] = {}
        # IP-1102 (FR-7220) — the vignette exactly as authored, captured before ``build_world``
        # (which stamps defaults such as an orbit epoch onto the shared model in place).
        self._authored_content = vignette.model_dump(mode="json")
        self.world, self.ctx = build_world(vignette, overrides)
        # IP-1101 — the assets the loaded vignette itself produced; anything later in the replay
        # baseline is a White Cell force edit and is written into the save's content portion.
        self._built_asset_ids = frozenset(self.world.assets)
        # IP-1102 (FR-7220) — each built asset's form at construction, to tell a pre-start edit
        # (differs from the baseline later) from an untouched asset (left verbatim in content).
        self._built_asset_forms = {i: a.model_dump() for i, a in self.world.assets.items()}
        self.load_warnings: list[str] = []   # IP-1101 — set by from_state; never part of the world
        self.sim = Simulation(self.world, seed=seed)
        self.sim.register_handler("inject", self._h_inject)
        self.sim.register_handler("condition_check", self._h_condition_check)
        # IP-1066 (FR-4450) — White Cell cancel/edit of a pending inject, as a logged action.
        self.sim.register_handler("inject_admin", self._h_inject_admin)
        self._white_inject_seq = 0   # handles white-<n> for White future-dated injects (never reused)
        from spacesim.engine.effects import ModerateEffectResolver
        self.osys = OrderSystem(
            self.sim, roe=dict(self.ctx.roe), gating_rules=list(self.ctx.gating_rules),
            resolver=ModerateEffectResolver(detectability_config=list(self.ctx.detectability_config)),
        )
        self.bus = BusSystem(self.sim, tick_period_s=BUS_TICK_PERIOD_S)
        # IP-1230 (FR-4440) — opt-in environmental anomalies; scheduled only when declared.
        self.sim.register_handler("env_anomaly_check", self._h_env_anomaly_check)
        self.recovery = RecoverySystem(
            self.sim,
            difficulty=self.ctx.param_values.get("safe_mode_recovery_difficulty", "realistic"),
            root_cause_persists=bool(self.ctx.param_values.get("safe_mode_root_cause_persists", True)),
            access_config=self.osys.access_config,
        )
        # Mock SSN — per-cell networks, request-tasked. Constructed always (empty dict if vignette opted out).
        # Former future-work list §7 — optional per-cell collection budget. Vignette params:
        #   ssn_blue_budget / ssn_red_budget (int); None = unlimited (legacy default).
        ssn_budgets = None
        bbudget = self.ctx.param_values.get("ssn_blue_budget")
        rbudget = self.ctx.param_values.get("ssn_red_budget")
        if overrides is not None:
            bbudget = overrides.get("ssn_blue_budget", bbudget)
            rbudget = overrides.get("ssn_red_budget", rbudget)
        if bbudget is not None or rbudget is not None:
            ssn_budgets = {}
            if bbudget is not None: ssn_budgets["blue"] = int(bbudget)
            if rbudget is not None: ssn_budgets["red"] = int(rbudget)
        # Former future-work list §7 — third-party / commercial SSN feed. Vignette param
        # ssn_commercial_dispersion (off|sparse|regional|global|proliferated) opts in.
        ssn_nets = dict(self.ctx.ssn_networks)
        ccdisp = self.ctx.param_values.get("ssn_commercial_dispersion", "off")
        if overrides is not None:
            ccdisp = overrides.get("ssn_commercial_dispersion", ccdisp)
        if str(ccdisp) not in ("off", ""):
            from spacesim.engine.ssn import instantiate_network as _ssn_instantiate
            # Network is keyed "commercial" (so submit_request finds it via req.network); sensors
            # themselves are owned 'neutral' since Sensor.owner is Literal[blue|red|neutral].
            cnet = _ssn_instantiate(self.world, "commercial", str(ccdisp),
                                     affiliation="commercial", sensor_owner="neutral")
            if cnet is not None:
                ssn_nets["commercial"] = cnet
        self.ssn = SSNSystem(self.sim, ssn_nets,
                              access_config=self.osys.access_config, budgets=ssn_budgets)
        # Former future-work list §7: organic→SSN auto-cueing. Opt-in via parameter ssn_auto_cue (vignette
        # default OR session override accepted, since not every vignette declares the dial).
        ssn_auto = bool(self.ctx.param_values.get("ssn_auto_cue", False))
        if not ssn_auto and overrides is not None:
            ssn_auto = bool(overrides.get("ssn_auto_cue", False))
        if ssn_auto and self.ctx.ssn_networks:
            self.osys.auto_cue_ssn = self.ssn
        self.started = False
        self.horizon = self.ctx.start_epoch + int(self.vignette.estimated_duration_min * 60 * 4 * 1_000_000)
        # Multiplayer/server-clock state. NOT engine state — never read by spacesim/engine/, so
        # determinism + import-guard stay intact. RLock so nested locked calls can't deadlock.
        self._lock = threading.RLock()
        self._clock_running = False
        self._wall_anchor: float | None = None   # epoch seconds (time.time())
        self._sim_anchor: int | None = None      # sim microseconds at the wall anchor
        self._rate = 1.0                             # sim seconds per wall second
        # Audit Jun 2026 §F2 — clock-lag watchdog. The 24/48-satellite "cap" is
        # not an engine limit; it was sized for typical White-Cell hardware.
        # User-authored vignettes can carry more, but if catch_up() takes long
        # enough that the wall clock outruns the sim repeatedly, the hardware
        # is insufficient for this scenario and White Cell needs to know.
        self._catch_up_lag_history: list[float] = []  # last few catch_up wall-cost samples (s)
        self._clock_lag_warning: dict | None = None  # surfaced by clock_state()

    # -- seat-to-role assignment (IP-1151, FR-4210) -----------------------------
    def assign_role(self, seat: str, asset_or_constellation: str, role: str) -> None:
        self.role_assignments[seat] = {"asset_or_constellation": asset_or_constellation, "role": role}

    @staticmethod
    def _role_covers(assigned: str, required: str) -> bool:
        """A "both" assignment covers any requirement; otherwise the roles must match exactly."""
        return assigned == "both" or assigned == required

    # -- role-scoped command enforcement (IP-1160, FR-3510/FR-3520) -------------------------------
    # "seat" here is the OPERATOR seat (the key of ``role_assignments``), not the console seat
    # (``cell``). It is client-asserted like every seat in the LAN trust model: omitting it skips
    # the gate; this adds a structural rejection rule, not authentication.
    @staticmethod
    def _entry_covers(name: str, asset) -> bool:
        """A roles_needed entry / a binding names an asset by its id or by its ``group``."""
        return name == asset.id or (asset.group is not None and name == asset.group)

    def _roles_needed_covers(self, asset) -> bool:
        return any(self._entry_covers(r.asset_or_constellation, asset) for r in self.vignette.roles_needed)

    def role_scope_check(self, seat: str | None, order: Order) -> str | None:
        """Pure. A reason code if this operator ``seat`` may not send ``order``, else ``None``.
        Gate applies only to a ``command`` (bus/payload/defense verb) on a known asset that some
        ``roles_needed`` entry covers, and only when a seat is named."""
        if not seat or order.action != "command":
            return None
        params = order.params
        verb = params.get("verb") if isinstance(params, dict) else None
        if verb is not None and not isinstance(verb, str):
            return None                  # a malformed verb is the engine's `invalid_param`, never a 500
        asset = self.sim.world.assets.get(order.actor)
        if asset is None or not self._roles_needed_covers(asset):
            return None
        if order.cell != "white" and asset.owner != order.cell:
            return None          # ownership first (VR-1160 M-4): the engine answers `not_owner`, seat-independent
        binding = self.role_assignments.get(seat)
        if (binding is None or not self._entry_covers(binding["asset_or_constellation"], asset)
                or binding["role"] not in ("bus", "payload", "both")):
            return "role_scope_not_assigned"
        scope = ROLE_SCOPE_BY_VERB.get(verb) if verb is not None else None
        if scope is None:
            return None                                  # the engine answers unknown_command
        if not self._role_covers(binding["role"], scope):
            return "role_scope_out_of_scope"
        return None

    def role_scope_for(self, seat: str | None, cell: str = "white") -> dict:
        """Read-only scope of one operator seat as seen from console seat ``cell``: the seat's
        binding, the role-gated assets, and which of those it is bound to. Fog: a Blue/Red caller
        sees only assets its own cell owns, and a binding that covers none of them is reported as
        unbound (indistinguishable from no binding), so one cell learns nothing of the other's
        assets or assignments. White sees every asset (facilitator)."""
        seat = seat or ""
        binding = self.role_assignments.get(seat)
        assets = [a for a in self.sim.world.assets.values() if cell == "white" or a.owner == cell]
        gated = sorted(a.id for a in assets if self._roles_needed_covers(a))
        bound = sorted(a.id for a in assets if binding is not None and a.id in gated
                       and self._entry_covers(binding["asset_or_constellation"], a))
        if cell != "white" and not bound:
            binding = None
        return {"seat": seat, "bound": binding is not None,
                "asset_or_constellation": binding["asset_or_constellation"] if binding else None,
                "role": binding["role"] if binding else None,
                "verbs": dict(ROLE_SCOPE_BY_VERB), "gated_assets": gated, "bound_assets": bound}

    @staticmethod
    def _role_refusal(reason: str) -> OrderAck:
        # Not registered with OrderSystem: no order id, no event-log entry, nothing to replay.
        return OrderAck(ok=False, id="", reason=reason, status="rejected")

    def staffing_report(self) -> list[dict]:
        """Every mandatory ``roles_needed`` entry with no covering seat assignment. Empty for a
        vignette that declares nothing (every vignette shipped before this package) — this method
        must never itself block a start; ``InProcessSession.start()`` is what gates on it."""
        return [
            {"asset_or_constellation": req.asset_or_constellation, "role": req.role, "mandatory": req.mandatory}
            for req in self.vignette.roles_needed
            if req.mandatory and not any(
                a["asset_or_constellation"] == req.asset_or_constellation and self._role_covers(a["role"], req.role)
                for a in self.role_assignments.values()
            )
        ]

    # -- lifecycle -------------------------------------------------------------
    def start(self) -> None:
        self.started = True
        self._arm_schedule(self.sim.clock.now, initial=True)
        self.set_clock(True)   # auto-start real-time clock (matches "Start begins ticking" UX)

    def _arm_schedule(self, from_t: int, initial: bool = False) -> None:
        """(Re)queue bus ticks and scripted time-injects after ``from_t`` — also used after a
        rewind, since a rewind clears pending future events.

        IP-1061 (BL-0062, A1): the *initial* arm at ``start()`` uses ``at >= from_t`` so an inject
        scripted for exactly the start epoch (``at_sim_s: 0``) fires rather than being silently
        skipped by a strict ``>``. A *re-arm* after a rewind still guards with ``at > from_t`` for
        everything strictly in the future, but additionally re-arms an inject whose scheduled time
        equals ``from_t`` only if no retained event-log entry shows it already fired — a rewind
        keeps every entry with ``sim_time <= t`` (``engine/simulation.py``'s ``rewind_to()``), so an
        inject that already fired at exactly ``from_t`` is found there and is not re-queued
        (no double fire), while one that never fired (e.g. rewinding to the start epoch before the
        first ``advance_to``) is re-armed (not lost)."""
        # IP-1064 (BL-0132) — both tick grids stay anchored to the session start epoch, so a re-arm
        # after a rewind to a time between ticks does not shift them.
        anchor = self.ctx.start_epoch
        self.bus.schedule_ticks(BUS_TICK_PERIOD_S, until=self.horizon, start=from_t, anchor=anchor)
        # IP-1062 (FR-4420) — only when the vignette actually declares a condition-triggered
        # inject, so the other 18 of 19 library vignettes gain zero extra eventlog entries.
        if any((inj.trigger or {}).get("type") == "condition" for inj in self.vignette.injects):
            step = int(BUS_TICK_PERIOD_S * 1_000_000)
            t = (anchor + ((from_t - anchor) // step) * step if from_t >= anchor else from_t) + step
            while t <= self.horizon:
                self.sim.schedule(t, "condition_check")
                t += step
        # IP-1230 (FR-4440, ADR-0039 decision 8) — only when the vignette declares an
        # environmental-anomaly block, so no other vignette gains an eventlog entry or RNG draw.
        if self.vignette.environmental_anomalies:
            step = int(BUS_TICK_PERIOD_S * 1_000_000)
            t = (anchor + ((from_t - anchor) // step) * step if from_t >= anchor else from_t) + step
            while t <= self.horizon:
                self.sim.schedule(t, "env_anomaly_check")
                t += step
        fired_at_from_t: set[str] | None = None
        if not initial:
            fired_at_from_t = {
                e.payload.get("inject_id") for e in self.sim.eventlog.entries
                if e.kind == "inject" and e.sim_time == from_t
            }
        for inj in self.vignette.injects:
            trig = inj.trigger or {}
            if trig.get("type") == "time" and "at_sim_s" in trig:
                at = self.ctx.start_epoch + int(float(trig["at_sim_s"]) * 1_000_000)
                if initial:
                    schedule = at >= from_t
                else:
                    schedule = at > from_t or (at == from_t and inj.id not in fired_at_from_t)
                if schedule:
                    self.sim.schedule(at, "inject", {"effects": inj.effects, "inject_id": inj.id})
        # IP-1066 (FR-4450, Design Decision 8) — a rewind cleared the scheduler; re-arm each edited,
        # still-pending time inject from the retained `inject_admin` history (the original vignette
        # events above are skipped by `_h_inject` because an override exists).
        if not initial:
            for handle, ov in self._inject_overrides(from_t + 1).items():
                if (ov["cancelled"] or ov.get("trigger") != "time" or ov.get("at") is None
                        or ov["at"] < from_t or self._inject_applied(handle, from_t + 1)):
                    continue
                self.sim.schedule(ov["at"], "inject",
                                  {"effects": ov["effects"], "inject_id": handle, "rev": ov["rev"]})

    # -- time control ----------------------------------------------------------
    def _span_ceiling(self) -> int:
        """IP-1076 (FR-4330) — the last instant a clock advance may reach: ``start_epoch`` plus the
        same 366-day span a save may carry (``MAX_SAVE_SPAN_US``), so controls and save agree."""
        return self.ctx.start_epoch + self.MAX_SAVE_SPAN_US

    @staticmethod
    def _require_finite(name: str, value) -> None:
        """IP-1082 (NFR-1600, FR-4330) — the manager-level backstop behind the route layer's shared
        non-finite check: a non-HTTP caller cannot poison a session with ``NaN``/``Infinity`` either.
        IP-1095 (BL-0457) — an ``int`` is always finite: ``math.isfinite`` is applied to floats only,
        since it raises ``OverflowError`` on an ``int`` too large for a float."""
        import math
        if isinstance(value, bool) or not isinstance(value, (int, float)) \
                or (isinstance(value, float) and not math.isfinite(value)):
            raise ValueError(f"{name} must be a finite number (got {value!r}); state and clock unchanged")

    def step(self, dt_sim_s: float) -> None:
        # IP-1076 (FR-4330, NFR-1600) — refuse a non-finite / negative / out-of-span step before
        # the integer conversion (a huge float must not reach ``int()`` as an OverflowError).
        if isinstance(dt_sim_s, bool) or not isinstance(dt_sim_s, (int, float)) \
                or dt_sim_s != dt_sim_s or dt_sim_s in (float("inf"), float("-inf")):  # noqa: PLR0124 — NaN test; math.isnan would raise OverflowError on a huge int
            raise ValueError(f"step must be a finite number of sim seconds (got {dt_sim_s!r})")
        if dt_sim_s < 0:
            raise ValueError(f"step cannot move time backwards (dt_sim_s={dt_sim_s}); use rewind")
        if dt_sim_s * 1_000_000 > self.MAX_SAVE_SPAN_US:
            raise ValueError(self._span_message(self.sim.clock.now + self.MAX_SAVE_SPAN_US + 1))
        self.advance_to(self.sim.clock.now + int(dt_sim_s * 1_000_000))

    def _span_message(self, t: int) -> str:
        days = self.MAX_SAVE_SPAN_US // (86400 * 1_000_000)
        return (f"advance target {t} is beyond the exercise span "
                f"(start_epoch + {days} days = {self._span_ceiling()}, sim microseconds); "
                "state and clock unchanged")

    def advance_to(self, t: int) -> None:
        # IP-1076 (FR-4330, NFR-1600) — an advance stays inside [now, start_epoch + 366 days];
        # raised before any state changes. ``Simulation.advance_to`` is unchanged.
        self._require_finite("advance target", t)
        now = self.sim.clock.now
        if t < now:
            raise ValueError(f"advance target {t} is earlier than now={now}; "
                             "time cannot move backwards (use rewind); state and clock unchanged")
        if t > self._span_ceiling():
            raise ValueError(self._span_message(t))
        self.sim.advance_to(t)
        self.world = self.sim.world
        # Re-anchor so a manual jump doesn't get instantly "undone" by a stale wall-clock anchor.
        if self._clock_running:
            self._wall_anchor = _time.time()
            self._sim_anchor = self.sim.clock.now

    # -- server-authoritative real-time clock (multiplayer) -------------------
    def set_clock(self, running: bool, rate: float = 1.0) -> None:
        """Arm or disarm the wall-clock anchor used by ``catch_up``.

        Pausing folds the elapsed real time into the sim first, so the clock freezes at the
        correct sim instant. Resuming starts a fresh anchor from the current sim time.

        IP-1082 (NFR-1600, FR-4330) — refused with ``ValueError`` before anything changes: a
        non-finite ``rate`` (even when pausing, where it is otherwise ignored), or, when running,
        a ``rate`` outside ``(0, MAX_CLOCK_RATE]``.
        """
        self._require_finite("clock rate", rate)
        if running and not (0 < rate <= self.MAX_CLOCK_RATE):
            raise ValueError(f"clock rate {rate!r} is outside (0, {self.MAX_CLOCK_RATE}] sim seconds per "
                             "wall second; the clock is unchanged")
        if running:
            self._wall_anchor = _time.time()
            self._sim_anchor = self.sim.clock.now
            self._rate = float(rate)
            self._clock_running = True
        else:
            self._catch_up_locked()
            self._clock_running = False
            self._wall_anchor = None
            self._sim_anchor = None

    def _catch_up_locked(self) -> None:
        """Advance the sim to the wall-derived target. No-op if not running or target<=now.

        Caller must already hold ``self._lock``. Safe because ``sim.advance_to`` raises only
        when target<current; the explicit guard against ``sim.clock.now`` makes a stale or
        equal wall reading a true no-op.

        Audit Jun 2026 §F2 — instrument the advance with a wall-cost sample so
        the watchdog can detect hardware-insufficient sessions.
        """
        if not self._clock_running or self._wall_anchor is None:
            return
        elapsed_before = _time.time() - self._wall_anchor
        target = self._sim_anchor + int(elapsed_before * self._rate * 1_000_000)
        # IP-1076 (FR-4330) — the running clock stops at the span's end (pinned, not paused).
        target = min(target, self._span_ceiling())
        if target > self.sim.clock.now:
            wall_before = _time.time()
            self.sim.advance_to(target)
            self.world = self.sim.world
            wall_cost = _time.time() - wall_before
            # We measured wall_cost s of compute to advance the sim ahead.
            # If wall_cost >= ~0.5 * (catch-up interval), the next tick will
            # consistently fall further behind real time.
            self._record_catch_up_lag(wall_cost, target_us=target)

    def _record_catch_up_lag(self, wall_cost_s: float, target_us: int) -> None:
        """Audit Jun 2026 §F2 — clock-lag watchdog.

        Keeps a short ring of recent ``advance_to`` wall-cost samples. If the
        recent average exceeds a threshold (i.e. we're spending most of the
        polling window catching up), set a warning the UI will surface to
        White Cell so they know the scenario is too heavy for the hardware.
        """
        self._catch_up_lag_history.append(wall_cost_s)
        # Keep last 8 samples (~12 s of poll history at the default 1.5 s tick).
        if len(self._catch_up_lag_history) > 8:
            self._catch_up_lag_history.pop(0)
        if len(self._catch_up_lag_history) < 4:
            return
        avg = sum(self._catch_up_lag_history) / len(self._catch_up_lag_history)
        # Threshold: catch_up consistently >300 ms means we're using >20 % of a
        # 1.5 s poll just advancing — about to fall behind real time.
        if avg > 0.3:
            asset_count = len(self.world.assets) if self.world is not None else 0
            self._clock_lag_warning = {
                "severity": "high" if avg > 0.8 else "medium",
                "avg_wall_cost_s": round(avg, 3),
                "asset_count": asset_count,
                "message": (
                    f"Server clock lag — average catch_up wall cost {avg:.2f}s "
                    f"with {asset_count} assets. Hardware insufficient for this "
                    f"scenario; consider a smaller fleet, slower rate, or a "
                    f"more capable host."
                ),
            }
        else:
            self._clock_lag_warning = None

    def catch_up(self) -> None:
        with self._lock:
            self._catch_up_locked()

    def clock_state(self) -> dict:
        return {
            "running": self._clock_running,
            "rate": self._rate,
            "now": self.sim.clock.now,
            # IP-1074 — the exercise's first instant; the lower bound of a valid rewind.
            "start_epoch": self.ctx.start_epoch,
            # Audit Jun 2026 §F2 — None when healthy, dict when lagging.
            "lag_warning": self._clock_lag_warning,
        }

    def rewind_to(self, t: int) -> None:
        # IP-1074 (FR-4310, NFR-1600) — a rewind stays inside the exercise's own span
        # [start_epoch, now]; raised before any state changes. ``Simulation.rewind_to`` is unchanged.
        self._require_finite("rewind target", t)
        lo, hi = self.ctx.start_epoch, self.sim.clock.now
        if not (lo <= t <= hi):
            raise ValueError(
                f"rewind target {t} is outside the exercise span [start_epoch={lo}, now={hi}] "
                "(sim microseconds); use start_epoch to rewind to the start")
        self.sim.rewind_to(t)
        self._rebind()
        if self.started:
            self._arm_schedule(t)
        # Re-anchor at the rewound time so the wall clock can't snap the sim back to where it was.
        if self._clock_running:
            self._wall_anchor = _time.time()
            self._sim_anchor = self.sim.clock.now

    def undo_last(self, n: int = 1) -> None:
        # IP-1075 (FR-4310, NFR-1600) — nothing to undo (or n < 1) is refused before any state
        # changes; an undo that drops every entry lands on start_epoch, never before it.
        self._require_finite("undo count", n)
        if n < 1 or not self.sim.eventlog.entries:
            raise ValueError("nothing to undo" if n >= 1 else f"undo count must be at least 1 (got {n})")
        self.sim.undo_last(n)
        floor = self.ctx.start_epoch
        if self.sim.clock.now < floor:      # belt and braces; the engine already lands >= start
            self.sim._rebuild(stop_time=floor)
        self._rebind()
        if self.started:
            # Like rewind_to: the rebuild dropped the scheduler, so re-queue ticks/injects.
            self._arm_schedule(self.sim.clock.now)
        if self._clock_running:
            self._wall_anchor = _time.time()
            self._sim_anchor = self.sim.clock.now

    def _rebind(self) -> None:
        # After a replay-based rewind the world object is fresh; repoint live references at it.
        self.world = self.sim.world
        self.osys.world = self.sim.world
        self.osys.orders.clear()           # queued events were dropped by the rewind
        # IP-1270 (FR-3430, Design Decision 2) — a pending-approval order still awaiting a
        # decision is discarded on rewind/undo, same as any other queued-not-yet-executed order.
        self.osys._pending.clear()
        self.osys._sensor_bookings.clear()
        self.osys._order_sensor.clear()
        self.osys._pass_bookings.clear()
        self.osys._order_pass.clear()
        # Rebuild sensor bookings from executed observe events still in the (truncated) eventlog.
        for entry in self.sim.eventlog.entries:
            if entry.kind == "execute_observe":
                sid = entry.payload.get("sensor_id")
                win_end = entry.payload.get("window_end")
                if sid and win_end:
                    self.osys._sensor_bookings.setdefault(sid, []).append((entry.sim_time, win_end))
        # SSN requests + bookings + in-flight counters are all gone with the rewind too.
        self.ssn.requests.clear()
        self.ssn._bookings.clear()
        for c in self.ssn._inflight:
            self.ssn._inflight[c] = 0
        self.ssn._counter = 0

    # -- intents ---------------------------------------------------------------
    def issue_order(self, cell: str, order: Order, seat: str | None = None) -> OrderAck:
        order.cell = cell
        refused = self.role_scope_check(seat, order)       # IP-1160 (FR-3520): before OrderSystem
        if refused:
            return self._role_refusal(refused)
        result = self.osys.issue(order)
        return self._order_ack(result)

    def validate_order(self, cell: str, order: Order, seat: str | None = None) -> OrderAck:
        """Dry-run an order for the UI: would it be accepted, with which window/path, or why not?

        Read-only (no scheduling, no registry, no bookings) so the console can pre-disable buttons
        and preview the scheduled window without mutating the session (button-state contract, GDS-08 §6).
        """
        order.cell = cell
        refused = self.role_scope_check(seat, order)       # IP-1160 (FR-3520): mirrors issue_order
        if refused:
            return self._role_refusal(refused)
        result = self.osys.dry_run(order)
        return self._order_ack(result)

    @staticmethod
    def _order_ack(result: Order) -> OrderAck:
        return OrderAck(
            ok=result.status != "rejected",
            id=result.id,
            reason=result.fail_reason or "",
            status=result.status,
            earliest_window=result.earliest_window,
            delivery_path=result.delivery_path,
        )

    def _authoring_problems(self, asset: Asset) -> list[str]:
        """IP-1086 — the shared asset validator (``content/vignette.py``) at this session's own
        exercise start epoch (equal to the vignette's ``start_epoch_utc`` by construction)."""
        from spacesim.content.vignette import asset_authoring_problems
        return asset_authoring_problems(asset, self.ctx.start_epoch)

    def add_tle(self, asset_id: str, line1: str, line2: str, owner: str = "blue", kind: str = "satellite") -> tuple[bool, str]:
        """White-Cell force edit: add a real named satellite by TLE (validated via sgp4)."""
        if self.started:
            return False, "cannot edit force after start"
        return self._force_add_tle_object(asset_id, line1, line2, owner, kind)

    # IP-1190 (FR-5220) — the per-object body `add_tle` used to inline, extracted so the new
    # bulk-import path reuses the exact same construction/validation, unchanged, for its
    # single-object TLE case (Files to Modify's own "behavior-preserving refactor" instruction).
    def _force_add_tle_object(self, asset_id: str, line1: str, line2: str, owner: str, kind: str) -> tuple[bool, str]:
        l1, l2 = line1.strip(), line2.strip()
        if not (l1.startswith("1 ") and l2.startswith("2 ") and len(l1) >= 69 and len(l2) >= 69):
            return False, "invalid TLE: expected two 69-char lines starting with '1 ' and '2 '"
        orbit = OrbitState(source="tle", tle_line1=line1, tle_line2=line2, epoch=self.ctx.start_epoch)
        try:
            asset = Asset(id=asset_id, owner=owner, kind=kind, orbit=orbit)
        except Exception as exc:  # noqa: BLE001 — malformed TLE/asset is a normal rejection, not a crash
            return False, f"invalid TLE: {exc}"
        # IP-1086 — the shared validator: the TLE must propagate at the exercise start epoch.
        problems = self._authoring_problems(asset)
        if problems:
            return False, f"invalid TLE for asset {asset_id!r}: " + "; ".join(problems)
        self.world.assets[asset_id] = asset
        self.sim._initial_state = self.world.model_dump()  # re-baseline so rewind keeps the edit
        return True, ""

    # IP-1190 (FR-5220) — the CCSDS OMM sibling of `_force_add_tle_object`. OMM's Keplerian
    # mean-elements set maps onto the existing `OrbitState(source="kepler", ...)` shape exactly;
    # the one conversion needed (mean anomaly -> true anomaly at epoch) reuses the new
    # `engine/orbit.py::mean_to_true()`. Mirrors the TLE helper's error-handling shape: any
    # exception while building elements becomes a per-object failure string, never propagates.
    # Like `add_tle`, the elements are anchored at the session's own `ctx.start_epoch` rather
    # than the OMM's own `EPOCH` field — the same simplification `add_tle` already makes for a
    # TLE's own epoch, kept consistent rather than introducing a second epoch-handling
    # convention in the same package.
    def _force_add_omm_object(self, asset_id: str, elements: dict, owner: str, kind: str) -> tuple[bool, str]:
        required = ("a_m", "e", "i_deg", "raan_deg", "argp_deg", "mean_anomaly_deg")
        missing = [k for k in required if elements.get(k) is None]
        if missing:
            return False, f"invalid OMM element set: missing {', '.join(missing)}"
        try:
            from spacesim.engine.orbit import mean_to_true
            e = float(elements["e"])
            mean_anom_rad = math.radians(float(elements["mean_anomaly_deg"]))
            # An e outside [0, 1) has no mean->true conversion; leave ta at 0 and let the shared
            # IP-1086 validator below refuse the object with the same reason every path gives.
            ta_deg = math.degrees(mean_to_true(mean_anom_rad, e)) if 0.0 <= e < 1.0 else 0.0
            orbit = OrbitState(
                source="kepler",
                a_m=float(elements["a_m"]),
                e=e,
                i_deg=float(elements["i_deg"]),
                raan_deg=float(elements["raan_deg"]),
                argp_deg=float(elements["argp_deg"]),
                ta_deg=ta_deg,
                epoch=self.ctx.start_epoch,
            )
            asset = Asset(id=asset_id, owner=owner, kind=kind, orbit=orbit)
        except Exception as exc:  # noqa: BLE001 — malformed OMM elements are a normal rejection, not a crash
            return False, f"invalid OMM element set: {exc}"
        problems = self._authoring_problems(asset)   # IP-1086 — physical bounds, shared validator
        if problems:
            return False, f"invalid OMM element set for asset {asset_id!r}: " + "; ".join(problems)
        self.world.assets[asset_id] = asset
        self.sim._initial_state = self.world.model_dump()
        return True, ""

    def bulk_import(self, file_format: Literal["tle", "omm"], content: str,
                     assignments: dict[str, dict]) -> list[dict]:
        """White-Cell force edit: import many objects from one multi-object TLE or CCSDS OMM
        (KVN) file in a single operation (IP-1190, FR-5220) — generalizes, does not replace,
        `add_tle`'s single-object path. A per-object entry present in the file but absent from
        `assignments` is reported as a per-object failure, never silently dropped. A file
        recognized as neither format raises `ValueError` before any object is processed (Design
        Decision 1) — the caller's problem, not a per-object report."""
        if self.started:
            return []
        from spacesim.content.bulk_import import parse_ccsds_omm, parse_multi_tle
        objects = parse_multi_tle(content) if file_format == "tle" else parse_ccsds_omm(content)
        reports: list[dict] = []
        imported_as: dict[str, str] = {}   # IP-1065 (BL-0141) — asset id → raw id, this file only
        for obj in objects:
            raw_id = obj["raw_id"]
            assignment = assignments.get(raw_id)
            if assignment is None:
                reports.append({"raw_id": raw_id, "asset_id": None, "ok": False,
                                 "reason": "no side/template assignment provided"})
                continue
            asset_id = assignment.get("asset_id", raw_id)
            if asset_id in imported_as:
                reports.append({"raw_id": raw_id, "asset_id": asset_id, "ok": False,
                                 "reason": f"duplicate asset id {asset_id!r} in this file: already "
                                           f"imported from {imported_as[asset_id]!r}"})
                continue
            owner = assignment.get("owner", "blue")
            kind = assignment.get("kind", "satellite")
            if obj["format"] == "tle":
                ok, reason = self._force_add_tle_object(asset_id, obj["line1"], obj["line2"], owner, kind)
            else:
                ok, reason = self._force_add_omm_object(asset_id, obj, owner, kind)
            if ok:
                imported_as[asset_id] = raw_id
            reports.append({"raw_id": raw_id, "asset_id": asset_id, "ok": ok, "reason": reason})
        return reports

    def save_as_scenario(self, vignette_id: str, title: str,
                          classification: str = "UNCLASSIFIED-TRAINING") -> str:
        """IP-1200 (FR-5510) — save this session's current mid-exercise state (tracks, remaining
        resources, asset health, space weather) as a new vignette whose declared start is the
        save moment. Requires a started session (`SessionManager` has no "ended" lifecycle state
        — only `self.started` — so this is the only precondition there is to check); a draft
        (unstarted Creator) session already has its own dedicated save path (`save_vignette`
        below), unaffected by this method."""
        if not self.started:
            raise ValueError("cannot save-as-scenario: session has not been started")
        from spacesim.content.vignette_export import save_vignette
        return save_vignette(self.world, self.ctx, vignette_id, title,
                             classification=classification, start_epoch=self.sim.clock.now)

    # -- Vignette Creator UI surfaces (IP-1174) --------------------------------
    # One state, two views: every method below reads or mutates the same `self.world.assets`
    # dict the form UI and the JSON view both present — there is no second, cached
    # representation to fall out of sync with (FR-5120's own convergence requirement).

    def add_ground_asset(self, asset_id: str, lat_deg: float, lon_deg: float,
                         owner: str = "blue", kind: str = "ground_station") -> tuple[bool, str]:
        """White-Cell force edit: add a ground asset by lat/long (FR-5140's lat/long entry path,
        alongside `add_tle`'s orbital path). BL-0124 remediation: validates via `Asset` the same
        way `creator_set_state` does, so a malformed `owner`/`kind` or out-of-range lat/long
        rejects with `Ack(ok=False, ...)` instead of an unhandled 500."""
        if self.started:
            return False, "cannot edit force after start"
        from spacesim.engine.geometry import GeoPoint
        try:
            asset = Asset(id=asset_id, owner=owner, kind=kind,
                          location=GeoPoint(lat_deg=lat_deg, lon_deg=lon_deg))
        except Exception as exc:  # noqa: BLE001 — bad owner, kind or lat/long is a refusal (BL-0124), not a 500
            return False, f"invalid ground asset: {exc}"
        problems = self._authoring_problems(asset)   # IP-1086 — same id-charset rule as every path
        if problems:
            return False, f"invalid ground asset {asset_id!r}: " + "; ".join(problems)
        self.world.assets[asset_id] = asset
        self.sim._initial_state = self.world.model_dump()
        return True, ""

    def creator_state(self) -> dict:
        """FR-5120 — the JSON view's read: every asset, as the form UI would also see it."""
        return {"assets": [a.model_dump() for a in self.world.assets.values()]}

    def maneuver_ledger(self, cell: str, asset_id: str) -> list[dict] | None:
        """IP-1250 (FR-1320) — a derived, read-only per-asset manoeuvre ledger: no new persisted
        state, purely a filtered read of the existing `EventLog`. Excludes an execute-time
        re-validation failure (`applied=False`) — no delta-v was actually spent, so it belongs in
        `world.effect_log`'s failure record, not this ledger. Fog-scoped like `get_telemetry`:
        ``None`` when the cell doesn't own the asset (White sees any asset)."""
        if not self._owns(cell, asset_id):
            return None
        return [
            {
                "t": e.sim_time,
                "cost": e.payload.get("cost", 0.0),
                "purpose_tag": e.payload.get("purpose_tag", ""),
                "remaining_delta_v_ms": e.payload.get("remaining_delta_v_ms"),
            }
            for e in self.sim.eventlog.entries
            if e.kind == "execute_maneuver" and e.payload.get("actor") == asset_id
               and e.payload.get("applied", True)
        ]

    def creator_set_state(self, assets: list[dict]) -> tuple[bool, str]:
        """FR-5120 — the JSON view's write: replace the whole asset list atomically. Validates
        every entry via `Asset` before committing any of them, so a malformed JSON edit can't
        half-apply."""
        if self.started:
            return False, "cannot edit force after start"
        try:
            validated = {a["id"]: Asset.model_validate(a) for a in assets}
        except Exception as exc:  # noqa: BLE001 — any entry failure refuses the whole list atomically (FR-5120)
            return False, f"invalid asset list: {exc}"
        # IP-1086 — never-valid values are refused at edit time; incompleteness (FR-5312) is not.
        for aid, asset in validated.items():
            problems = self._authoring_problems(asset)
            if problems:
                return False, f"invalid asset {aid!r}: " + "; ".join(problems)
        self.world.assets = validated
        self.sim._initial_state = self.world.model_dump()
        return True, ""

    def creator_edit_asset(self, asset_id: str, patch: dict) -> tuple[bool, str]:
        """FR-5150 — edit an existing asset's fields in place (e.g. owner, kind, group)."""
        if self.started:
            return False, "cannot edit force after start"
        asset = self.world.assets.get(asset_id)
        if asset is None:
            return False, f"no such asset: {asset_id}"
        merged = {**asset.model_dump(), **patch, "id": asset_id}
        try:
            edited = Asset.model_validate(merged)
        except Exception as exc:  # noqa: BLE001 — a patch that fails validation is a refusal (FR-5150)
            return False, f"invalid edit: {exc}"
        problems = self._authoring_problems(edited)   # IP-1086
        if problems:
            return False, f"invalid edit of asset {asset_id!r}: " + "; ".join(problems)
        self.world.assets[asset_id] = edited
        self.sim._initial_state = self.world.model_dump()
        return True, ""

    def creator_delete_asset(self, asset_id: str) -> tuple[bool, str]:
        """FR-5150 — remove an asset from the draft/pre-start force."""
        if self.started:
            return False, "cannot edit force after start"
        if asset_id not in self.world.assets:
            return False, f"no such asset: {asset_id}"
        del self.world.assets[asset_id]
        self.sim._initial_state = self.world.model_dump()
        return True, ""

    def creator_scene(self) -> dict:
        """FR-5130 — ground-truth 2D/3D preview: every asset at its true position, with no
        `CellController` fog-of-war filtering. `session/scene.py`'s `build_scene(world, cell)`
        filters internally to assets owned by exactly `cell` (it's the per-cell belief renderer,
        not a ground-truth mode), and `Asset.owner` is one of {blue, red, neutral} — never
        "white" — so a single `build_scene(world, "white")` call would always return an empty
        scene. Ground truth is the union of every owner's own (unfiltered-for-itself) scene;
        this composes `build_scene()` unmodified once per owner and merges the results, still
        with no `CellController` import or call anywhere in this method."""
        merged_assets: list = []
        sun_lat = sun_lon = 0.0
        for owner in ("blue", "red", "neutral"):
            s = build_scene(self.world, owner)
            merged_assets.extend(s.assets)
            sun_lat, sun_lon = s.sun_lat_deg, s.sun_lon_deg
        return {"cell": "godview", "now": self.world.now, "sun_lat_deg": sun_lat,
                "sun_lon_deg": sun_lon, "assets": [a.model_dump() for a in merged_assets],
                # No cross-cell tracks/footprints exist in ground-truth mode (every asset is
                # already rendered directly, at its true position) — empty so the existing
                # drawMap()/Globe.render() consumers (which iterate scene.tracks unconditionally)
                # work unmodified against this scene shape too.
                "tracks": [], "footprints": []}

    def declare_seats(self, cell: str, count: int) -> list[str]:
        """FR-5160 — generate `count` seat identifiers for `cell` (e.g. `blue-1`..`blue-N`),
        replacing any previous declaration for that cell. The seat/role matrix UI then calls the
        existing `assign_role` once per checked cell — this only creates the seat ids to check
        against, reusing IP-1151's mechanism unmodified."""
        seats = [f"{cell}-{i}" for i in range(1, count + 1)]
        self.seats_declared[cell] = seats
        return seats

    # -- command queue --------------------------------------------------------
    def list_orders(self, cell: str) -> list[dict]:
        """The cell's order queue (white sees all). Display status flips queued→executed past the window."""
        now = self.sim.clock.now
        out = []
        for o in self.osys.orders.values():
            if cell != "white" and o.cell != cell:
                continue
            status = o.status
            if status == "queued" and o.earliest_window and now > o.earliest_window[0]:
                status = "executed"
            out.append({"id": o.id, "cell": o.cell, "actor": o.actor, "action": o.action,
                        "target": o.target, "status": status, "delivery_path": o.delivery_path,
                        "window": o.earliest_window, "reason": o.fail_reason,
                        "issued_at": o.issued_at})
        return out

    def cancel_order(self, cell: str, order_id: str) -> bool:
        o = self.osys.orders.get(order_id)
        if o is None or (cell != "white" and o.cell != cell):
            return False
        return self.osys.cancel(order_id)

    def decide_gated_order(self, cell: str, order_id: str, approve: bool) -> tuple[bool, str]:
        """IP-1270 (FR-3430) — approve/deny a pending-approval order; only the gate's own
        required_role cell may decide."""
        return self.osys.decide_gated_order(cell, order_id, approve)

    def issue_roe_change(self, cell: str, target_cell: str, flag: str, value: bool) -> tuple[bool, str]:
        """IP-1270 (FR-3440) — a controller-issued, live, logged mid-session ROE-flag change."""
        return self.osys.issue_roe_change(cell, target_cell, flag, value)

    def windows_ahead(self, cell: str, asset_id: str, horizon_s: float = 6 * 3600, limit: int = 16):
        """Upcoming command-uplink + telemetry-downlink windows for an own satellite (pass timeline)."""
        if not self._owns(cell, asset_id):
            return None
        asset = self.sim.world.assets.get(asset_id)
        if asset is None or asset.orbit is None:
            return {"asset": asset_id, "now": self.sim.clock.now, "windows": []}
        ap = AccessProvider(scene_from_world(self.sim.world), config=self.osys.access_config)
        now = self.sim.clock.now
        hz = now + int(horizon_s * 1_000_000)
        stations = [i for i, a in self.sim.world.assets.items()
                    if a.owner == asset.owner and a.location is not None]
        wins = []
        try:
            for st in stations:
                for ch in (COMMAND_UPLINK, TELEMETRY_DOWNLINK):
                    for w in ap.windows(st, asset_id, ch, now, hz):
                        wins.append({"channel": ch, "via": st, "start": w.start, "end": w.end,
                                     "quality": round(w.quality, 2)})
        except (ValueError, ArithmeticError):
            # IP-1086 — an asset (or a peer in the scene) that cannot be propagated yields an empty,
            # flagged answer rather than a 500; read-only, nothing is logged or mutated.
            return {"asset": asset_id, "now": now, "windows": [], "error": "propagation_failed"}
        wins.sort(key=lambda w: w["start"])
        return {"asset": asset_id, "now": now, "horizon_s": horizon_s, "windows": wins[:limit]}

    def next_contacts(self, cell: str) -> dict:
        """Per own-satellite time of the next command/telemetry contact — the fleet-rail countdown (§4.1).

        One fog-filtered call the UI can make per tick instead of N per-asset window queries; reuses
        the same AccessProvider path as ``windows_ahead`` so the value matches the pass timeline.
        """
        nxt: dict[str, int | None] = {}
        for aid, a in self.sim.world.assets.items():
            if a.orbit is None or not self._owns(cell, aid):
                continue
            wa = self.windows_ahead(cell, aid)
            nxt[aid] = wa["windows"][0]["start"] if wa and wa["windows"] else None
        return {"now": self.sim.clock.now, "next": nxt}

    # -- safe-mode recovery (GDS-05 FR-B5; GDS-08 §7.4 recovery strip) ------
    _RECOVERY_STEPS = ("establish_contact", "dump_telemetry", "clear_fault", "restore_loads",
                       "set_attitude", "enable_payload", "verify_nominal")

    def recovery_status(self, cell: str, asset_id: str) -> dict | None:
        """Safe-mode + recovery state for the UI recovery strip (fog: own assets only)."""
        if not self._owns(cell, asset_id):
            return None
        a = self.sim.world.assets.get(asset_id)
        if a is None or a.bus_state is None:
            return None
        sm = a.bus_state.safe_mode
        return {
            "asset": asset_id,
            "safe_mode": a.bus_state.mode == "safe_mode",
            "confirmed": sm.defender_confirmed,
            "diagnosis": sm.defender_diagnosis,
            "passes_used": sm.passes_used,
            "passes_needed": self.recovery.passes_needed(),
            "blocked_reason": sm.blocked_reason,
            "steps": list(self._RECOVERY_STEPS),
        }

    def begin_recovery(self, cell: str, asset_id: str, via: str = "") -> dict:
        """Schedule the multi-pass recovery chain for a safed own satellite over command windows.

        Auto-selects an uplink station (the caller's ``via`` is tried first, then any own station
        with a command window) so the UI need not guess which ground site has a pass.
        """
        if not self._owns(cell, asset_id):
            return {"ok": False, "reason": "not_owner"}
        a = self.sim.world.assets.get(asset_id)
        if a is None or a.bus_state is None or not a.bus_state.safe_mode.active:
            return {"ok": False, "reason": "not_safed"}
        owner = a.owner
        stations = ([via] if via else []) + [
            sid for sid, s in self.sim.world.assets.items()
            if s.owner == owner and s.location is not None and sid != via
        ]
        for station in stations:
            res = self.recovery.begin_recovery(asset_id, station)
            if res.get("ok"):
                return {**res, "via": station}
        return {"ok": False, "reason": "no_pass"}

    # -- SSN (mock Space Surveillance Network — GDS-03 §2.3) -----------
    def submit_ssn_request(self, cell: str, intent: str, target: str, regime: str,
                           priority: str = "priority"):
        """Submit a per-cell SSN request — returns the SSNAck (assigned sensor + collect/product times)."""
        req = SSNRequest(id="", cell=cell, intent=intent, target=target, regime=regime, priority=priority)
        return self.ssn.submit_request(cell, req)

    def list_ssn_requests(self, cell: str) -> list[dict]:
        return self.ssn.list_requests(cell)

    def cancel_ssn_request(self, cell: str, rid: str) -> bool:
        return self.ssn.cancel_request(cell, rid)

    def ssn_coverage(self, cell: str, regime: str) -> dict:
        return self.ssn.coverage(cell, regime)

    def list_injects(self) -> list[dict]:
        return [{"id": i.id, "label": i.label, "trigger": (i.trigger or {}).get("type", "manual")}
                for i in self.vignette.injects]

    # -- pending-inject queue (IP-1066, FR-4450) ---------------------------------------------
    def _inject_overrides(self, before_t: int) -> dict[str, dict]:
        """Fold every ``inject_admin`` entry with ``sim_time < before_t`` (log order) into
        ``{handle: {rev, cancelled, trigger, at, effects}}``. Read only from the event log, so it
        is identical live and under replay (the `_fired_condition_inject_ids` pattern)."""
        out: dict[str, dict] = {}
        for e in self.sim.eventlog.entries:
            if e.kind != "inject_admin" or e.sim_time >= before_t:
                continue
            pl = e.payload
            out[pl["handle"]] = {"rev": pl["rev"], "cancelled": pl["action"] == "cancel",
                                 "trigger": pl.get("trigger"), "at": pl.get("at"),
                                 "effects": pl.get("effects")}
        return out

    def _inject_applied(self, handle: str, before_t: int) -> bool:
        """Whether an inject with this handle already fired (applied, not skipped) before ``before_t``."""
        for e in self.sim.eventlog.entries:
            if e.sim_time >= before_t:
                break
            if e.kind == "inject" and e.payload.get("inject_id") == handle and "skipped" not in e.payload:
                return True
        return False

    def pending_injects(self) -> list[dict]:
        """FR-4450 — every not-yet-fired inject, with edits applied and cancellations removed:
        ``{handle, source, trigger, at, effects}``, time injects by fire time, conditions last."""
        now = self.sim.clock.now
        ovs = self._inject_overrides(now + 1)
        rows: list[dict] = []
        fired_cond = self._fired_condition_inject_ids(now + 1)
        for inj in self.vignette.injects:
            trig = inj.trigger or {}
            ov = ovs.get(inj.id)
            if ov is not None and ov["cancelled"]:
                continue
            effects = ov["effects"] if ov is not None else inj.effects
            if trig.get("type") == "time" and "at_sim_s" in trig:
                at = ov["at"] if ov is not None else self.ctx.start_epoch + int(float(trig["at_sim_s"]) * 1_000_000)
                if at <= now or self._inject_applied(inj.id, now + 1):
                    continue
                rows.append({"handle": inj.id, "source": "vignette", "trigger": "time", "at": at, "effects": effects})
            elif trig.get("type") == "condition":
                if inj.id in fired_cond:
                    continue
                rows.append({"handle": inj.id, "source": "vignette", "trigger": "condition", "at": None,
                             "effects": effects})
        white: dict[str, dict] = {}
        for ev in self.sim.scheduler.pending():
            h = ev.payload.get("inject_id", "") if ev.kind == "inject" else ""
            if isinstance(h, str) and h.startswith("white-") and "rev" not in ev.payload:
                white.setdefault(h, {"at": ev.t, "effects": ev.payload.get("effects", [])})
        for h, ov in ovs.items():
            if h.startswith("white-") and ov.get("trigger") == "time":
                white.setdefault(h, {"at": ov["at"], "effects": ov["effects"]})
        for h, base in white.items():
            ov = ovs.get(h)
            if ov is not None and ov["cancelled"]:
                continue
            at = ov["at"] if ov is not None else base["at"]
            if at is None or at <= now or self._inject_applied(h, now + 1):
                continue
            rows.append({"handle": h, "source": "white", "trigger": "time", "at": at,
                         "effects": ov["effects"] if ov is not None else base["effects"]})
        rows.sort(key=lambda r: (r["at"] is None, r["at"] or 0))
        return rows

    def cancel_inject(self, handle: str) -> None:
        """FR-4450 — cancel a pending inject; it never fires. Raises ``ValueError`` (nothing
        changed) if no such inject is pending."""
        row = self._pending_row(handle)
        self._log_inject_admin(row, "cancel", row["effects"], row["at"])

    def edit_inject(self, handle: str, effects: list | None = None, at_sim_t: int | None = None) -> None:
        """FR-4450 — replace a pending inject's effects and/or (time injects only) fire time. The
        edited effects pass the IP-1063 whole-inject check; the edit is refused whole otherwise."""
        row = self._pending_row(handle)
        if isinstance(at_sim_t, bool):
            raise ValueError("edit rejected: at_sim_t must be a number, not a boolean")
        if effects is None and at_sim_t is None:
            raise ValueError("edit rejected: nothing to change (give effects and/or at_sim_t)")
        if at_sim_t is not None:
            if row["trigger"] != "time":
                raise ValueError(f"edit rejected: {handle!r} is condition-triggered and has no fire time")
            if int(at_sim_t) <= self.sim.clock.now:
                raise ValueError("edit rejected: at_sim_t must be after the current simulated time")
        new_effects = row["effects"] if effects is None else effects
        if effects is not None:
            problems = validate_inject_effects(self.sim.world, effects, check_targets=True, prop=self.osys.prop)
            if problems:
                raise ValueError("edit rejected: " + "; ".join(problems))
        new_at = row["at"] if at_sim_t is None else int(at_sim_t)
        rev = self._log_inject_admin(row, "edit", new_effects, new_at)
        if row["trigger"] == "time":
            self.sim.schedule(new_at, "inject", {"effects": new_effects, "inject_id": handle, "rev": rev})

    def _pending_row(self, handle: str) -> dict:
        for row in self.pending_injects():
            if row["handle"] == handle:
                return row
        raise ValueError(f"no pending inject {handle!r} (unknown, already fired, or cancelled)")

    def _log_inject_admin(self, row: dict, action: str, effects, at) -> int:
        """Record a cancel/edit as an ``inject_admin`` event at the current instant (ADR-0002) and
        apply it immediately, like ``fire_inject``'s immediate path. Returns the action's rev."""
        handle = row["handle"]
        rev = 1 + sum(1 for e in self.sim.eventlog.entries
                      if e.kind == "inject_admin" and e.payload.get("handle") == handle)
        now = self.sim.clock.now
        self.sim.schedule(now, "inject_admin", {"handle": handle, "action": action, "rev": rev,
                                                "trigger": row["trigger"], "at": at, "effects": effects})
        self.sim.advance_to(now)
        self.world = self.sim.world
        return rev

    def _h_inject_admin(self, world: WorldState, payload: dict, rng) -> None:
        """IP-1066 — the logged White action; its only state change is a White-only message."""
        if payload.get("action") == "schedule":     # IP-1083 — pure log record; no state, no message
            return
        verb = "cancelled" if payload.get("action") == "cancel" else "edited"
        world.messages.append({"to": ["white"], "text": f"inject {payload.get('handle')} {verb}", "t": world.now})

    # -- save / resume --------------------------------------------------------
    def save_state(self) -> dict:
        """A complete, serializable snapshot: history + pending events + the order queue.

        Resume is exact because the deterministic core re-derives state from (initial, seed,
        eventlog); pending scheduled events and the order registry are persisted alongside so
        queued orders, bus ticks, and scripted injects survive a save/load."""
        import copy

        from spacesim.version import simulator_version
        baseline = copy.deepcopy(self.sim._initial_state)
        # IP-1101 (FR-7220, Design Decision 2) — the vignette as originally loaded, verbatim, with
        # each force-added asset appended to its owner's list in the vignette file format.
        content = copy.deepcopy(self._authored_content)
        buckets = {"blue": content["blue_forces"], "red": content["red_forces"],
                   "neutral": content["neutral_forces"]}

        def _entry(adict: dict) -> dict:
            return {k: v for k, v in adict.items() if k != "owner"}

        # IP-1102 (FR-7220, BL-0352) — a built asset deleted or edited before start is reflected;
        # an untouched one stays exactly as authored.
        for aid in self._built_asset_ids:
            now = baseline["assets"].get(aid)
            if now is not None and now == self._built_asset_forms[aid]:
                continue
            for lst in buckets.values():
                lst[:] = [e for e in lst if e.get("id") != aid]
            if now is not None:
                buckets.setdefault(now["owner"], []).append(_entry(now))
        for aid, adict in baseline["assets"].items():
            if aid not in self._built_asset_ids:
                buckets[adict["owner"]].append(_entry(adict))
        return {
            "save_format": SAVE_FORMAT,
            "simulator_version": simulator_version(),
            "content": content,
            "baseline": baseline,
            "vignette_id": self.vignette.id,
            "overrides": dict(self.ctx.param_values),
            "classification": self.classification,
            "seed": self.sim._seed,
            "final_time": self.sim.clock.now,
            "started": self.started,
            # IP-1160 (FR-3520) — operator-seat bindings, so the role gate survives a resume.
            "role_assignments": copy.deepcopy(self.role_assignments),
            "eventlog": self.sim.eventlog.model_dump(),
            "pending": [{"t": ev.t, "kind": ev.kind, "actor": ev.actor, "payload": ev.payload, "tag": ev.tag}
                        for ev in self.sim.scheduler.pending()],
            "orders": [vars(o) for o in self.osys.orders.values()],
            "ssn_requests": [vars(r) for r in self.ssn.requests.values()],
        }

    # IP-1103 (Design Decision 2) — the longest span a save's replay may be asked to cover past the
    # exercise start epoch: one calendar year (366 days) of sim time. It exists to stop a
    # replay-cost request, not to model the exercise; it exceeds every shipped vignette's
    # 4x-estimated-duration horizon (the longest is 120 min x 4 = 8 h) and any test save.
    MAX_SAVE_SPAN_US = 366 * 86400 * 1_000_000

    @staticmethod
    def _check_final_time_span(final_time: int, vig) -> None:
        from spacesim.engine import simtime
        try:
            start = simtime.from_iso(vig.start_epoch_utc)
        except Exception:  # noqa: BLE001 — an unparseable epoch is refused by validate_vignette
            return
        if final_time < start:
            raise ValueError("save key 'final_time' is earlier than the exercise start epoch")
        if final_time > start + SessionManager.MAX_SAVE_SPAN_US:
            raise ValueError("save key 'final_time' is beyond the maximum span "
                             f"({SessionManager.MAX_SAVE_SPAN_US // (86400 * 1_000_000)} days past the start epoch)")

    @staticmethod
    def _eventlog_entry_count(log) -> int | None:
        """IP-1081 — entries in a save's event log, whichever shape carries them: a bare list, or
        the ``{"entries": [...]}`` object ``save_state`` writes. ``None`` = not countable."""
        if isinstance(log, list):
            return len(log)
        if isinstance(log, dict) and isinstance(log.get("entries"), list):
            return len(log["entries"])
        return None

    @staticmethod
    def validate_save(state: dict) -> None:
        """IP-1101 (Design Decision 5) / IP-1102 (FR-7230, NFR-1600) — refuse an unusable save
        before any replay: required keys and types for both formats, the self-contained content
        and baseline, and (legacy) that the vignette file the save depends on is available.
        Raises ``ValueError`` naming the problem."""
        from spacesim.engine.eventlog import EventLog
        if not isinstance(state, dict):
            raise ValueError("save is not a JSON object")
        if "save_format" in state:   # IP-1094 (FR-7230) — an unknown/future format is refused up front
            fmt = state["save_format"]
            if (isinstance(fmt, bool) or not isinstance(fmt, int)
                    or fmt not in SUPPORTED_SAVE_FORMATS):
                supported = ", ".join(str(f) for f in SUPPORTED_SAVE_FORMATS)
                raise ValueError(f"save_format {fmt!r} is not supported; "
                                 f"supported formats: legacy (absent), {supported}")
        selfc = bool(state.get("save_format"))
        required = (("content", "baseline", "seed", "eventlog", "final_time") if selfc
                    else ("vignette_id", "seed", "eventlog", "final_time"))
        for key in required:
            if key not in state or state[key] is None:
                raise ValueError(f"save is missing required key '{key}'")
        for key in ("seed", "final_time"):
            if isinstance(state[key], bool) or not isinstance(state[key], int):
                raise ValueError(f"save key '{key}' must be an integer")
        if not selfc and not isinstance(state["vignette_id"], str):
            raise ValueError("save key 'vignette_id' must be a string")
        # IP-1081 (NFR-3710) — bound the log before it is model-validated or replayed.
        n_entries = SessionManager._eventlog_entry_count(state["eventlog"])
        if n_entries is not None and n_entries > SessionManager.MAX_EVENTLOG_REPLAY_ENTRIES:
            raise ValueError(f"eventlog has {n_entries} entries; limit is "
                             f"{SessionManager.MAX_EVENTLOG_REPLAY_ENTRIES}")
        try:
            EventLog.model_validate(state["eventlog"])
        except Exception as exc:
            raise ValueError(f"save key 'eventlog' is malformed: {exc}") from exc
        for key, need in (("pending", ("t", "kind")), ("orders", ("cell", "actor", "action")),
                          ("ssn_requests", ("id", "cell", "intent", "target", "regime", "priority"))):
            rows = state.get(key)
            if rows is None:
                continue
            if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
                raise ValueError(f"save key '{key}' must be a list of objects")
            for i, r in enumerate(rows):
                miss = [n for n in need if n not in r]
                if miss:
                    raise ValueError(f"save key '{key}' has an entry missing {', '.join(miss)}")
                problem = _row_problem(key, r)
                if problem:
                    raise ValueError(f"save key '{key}' entry {i} is malformed: {problem}")
        # IP-1103 (Design Decision 3) — optional scalars the loader hands straight to the session.
        if state.get("overrides") is not None and not isinstance(state["overrides"], dict):
            raise ValueError("save key 'overrides' must be an object")
        if state.get("classification") is not None and not isinstance(state["classification"], str):
            raise ValueError("save key 'classification' must be a string")
        # IP-1160 — optional operator-seat bindings: {seat: {asset_or_constellation, role}}.
        ra = state.get("role_assignments")
        if ra is not None and (not isinstance(ra, dict) or not all(
                isinstance(k, str) and isinstance(v, dict)
                and isinstance(v.get("asset_or_constellation"), str) and isinstance(v.get("role"), str)
                for k, v in ra.items())):
            raise ValueError("save key 'role_assignments' must map seat names to "
                             "{asset_or_constellation, role} objects")
        # IP-1103 (Design Decision 2) — final_time lower bound: not before the last logged event.
        last_event = max((e.sim_time for e in EventLog.model_validate(state["eventlog"]).entries), default=0)
        if state["final_time"] < max(0, last_event):
            raise ValueError("save key 'final_time' is earlier than the save's last logged event")
        if not selfc:
            # IP-1102 Design Decision 2 — a legacy save resumes by id; say so when the file is gone.
            from spacesim.content.vignette import load_vignette as _load
            try:
                legacy_vig = _load(state["vignette_id"])
            except FileNotFoundError as exc:
                raise ValueError(f"the save depends on vignette '{state['vignette_id']}', which is "
                                 f"not available in the content directories") from exc
            SessionManager._check_final_time_span(state["final_time"], legacy_vig)
            return
        from spacesim.content.vignette import validate_vignette
        try:
            vig = Vignette.model_validate(state["content"])
        except Exception as exc:
            raise ValueError(f"save content portion is not a valid vignette: {exc}") from exc
        problems = validate_vignette(vig)
        if problems:
            raise ValueError("save content portion refused: " + "; ".join(
                f"{p['where']}: {p['reason']}" for p in problems))
        SessionManager._check_final_time_span(state["final_time"], vig)
        try:
            WorldState.model_validate(state["baseline"])
        except Exception as exc:
            raise ValueError(f"save replay baseline is not a valid world: {exc}") from exc

    @classmethod
    def from_state(cls, state: dict) -> SessionManager:
        from spacesim.content.vignette import load_vignette as _load
        from spacesim.engine.eventlog import EventLog
        from spacesim.version import simulator_version
        warnings: list[str] = []
        if state.get("save_format"):
            # IP-1101 (Design Decision 1) — build from the save's own content portion and install
            # its replay baseline; no vignette file is consulted.
            mgr = cls(Vignette.model_validate(state["content"]), overrides=state.get("overrides"),
                      seed=state["seed"], classification=state.get("classification"))
            mgr.sim._initial_state = state["baseline"]
            saved_v = state.get("simulator_version")
            if saved_v != simulator_version():
                warnings.append(f"this save was written by simulator version {saved_v}; "
                                f"this is {simulator_version()}")
        else:
            mgr = cls(_load(state["vignette_id"]), overrides=state.get("overrides"), seed=state["seed"],
                      classification=state.get("classification"))
            warnings.append(f"legacy save: it depended on the vignette file '{state['vignette_id']}' "
                            f"as it is now, not as it was when saved")
        mgr.load_warnings = warnings
        mgr.sim.eventlog = EventLog.model_validate(state["eventlog"])
        mgr.sim._rebuild(stop_time=state["final_time"])   # replay history → world + rng at save time
        mgr._rebind()
        for p in state.get("pending", []):
            mgr.sim.schedule(p["t"], p["kind"], p.get("payload"), actor=p.get("actor", "system"), tag=p.get("tag", ""))
        for od in state.get("orders", []):
            o = Order(**od)
            mgr.osys.orders[o.id] = o
        nums = [int(o.id.split("-")[1]) for o in mgr.osys.orders.values() if o.id.startswith("ord-")]
        mgr.osys._order_counter = max(nums, default=0)
        # IP-1087 (FR-3430) — gated orders awaiting a decision stay decidable across a resume.
        warnings.extend(mgr.osys.rebuild_pending())
        # SSN requests: rebuild the registry, in-flight counters, and sensor bookings from saved state.
        for rd in state.get("ssn_requests", []):
            r = SSNRequest(**rd)
            mgr.ssn.requests[r.id] = r
            if r.state == "SCHEDULED":
                mgr.ssn._inflight[r.cell] = mgr.ssn._inflight.get(r.cell, 0) + 1
                if r.assigned_sensor and r.collect_at is not None and r.product_at is not None:
                    mgr.ssn._bookings.setdefault(r.assigned_sensor, []).append((r.collect_at, r.product_at))
        rnums = [int(r.id.split("-")[1]) for r in mgr.ssn.requests.values() if r.id.startswith("ssn-")]
        mgr.ssn._counter = max(rnums, default=0)
        # IP-1066 — White inject handles are never reused across a save/resume.
        seen = [p.get("payload", {}).get("inject_id", "") for p in state.get("pending", [])]
        seen += [e.payload.get("inject_id", "") or e.payload.get("handle", "")
                 for e in mgr.sim.eventlog.entries if e.kind in ("inject", "inject_admin")]
        mgr._white_inject_seq = max((int(h.split("-", 1)[1]) for h in seen
                                     if isinstance(h, str) and h.startswith("white-")
                                     and h.split("-", 1)[1].isdigit()), default=0)
        mgr.started = state.get("started", False)
        mgr.role_assignments = {k: dict(v) for k, v in (state.get("role_assignments") or {}).items()}
        return mgr

    # -- fleet SOH rollup & alarms --------------------------------------------
    def alarms(self, cell: str) -> list[dict]:
        """Aggregate off-nominal symptoms across the cell's own assets (fog: own only)."""
        out = []
        t, seed = self.sim.clock.now, self.sim._seed
        for aid, a in self.sim.world.assets.items():
            if a.bus_state is None or (cell != "white" and a.owner != cell):
                continue
            for line in telemetry.subsystem_log(self.sim.world, aid, t, seed):
                out.append({"asset": aid, "text": line})
        for cons in self.sim.world.consequences:
            if cell == "white":
                out.append({"asset": "—", "text": f"political consequence: {cons.get('cause', '')} ({cons.get('severity', '')})"})
        return out

    def fire_inject(self, inject, at_sim_t: int | None = None) -> None:
        """Fire an inject immediately, or schedule it for ``at_sim_t`` (microseconds, abs sim time).

        ``inject`` may be a list of effects, a dict with ``{"effects": [...]}``, or an id string
        resolved against the loaded vignette.  When ``at_sim_t`` is set and > current sim time,
        the inject is scheduled deterministically through the event log so it replays exactly.

        IP-1063 (BL-0129/BL-0188): the whole effect list is validated first — structurally, and
        against FR-4430's target Precondition in the current world — and an invalid inject raises
        ``ValueError`` naming every problem, with nothing scheduled, applied, or logged (atomic).
        """
        if isinstance(at_sim_t, bool):     # IP-1084 (IP-1082 family): True would coerce to 1 = "now"
            raise ValueError("inject rejected: at_sim_t must be a number, not a boolean")
        effects = inject if isinstance(inject, list) else self._inject_effects(inject)
        problems = validate_inject_effects(self.sim.world, effects, check_targets=True,
                                           prop=self.osys.prop)
        if problems:
            raise ValueError("inject rejected: " + "; ".join(problems))
        now = self.sim.clock.now
        requested = int(at_sim_t) if at_sim_t is not None else now
        when = max(now, requested)   # past timestamps clamp to "now" (no backwards time travel)
        if when > now:
            # Former future-work list §11.D.19 — future-dated inject: schedule deterministically (replay-safe).
            # IP-1066 (FR-4450, Design Decision 1) — a stable handle so White can edit/cancel it.
            self._white_inject_seq += 1
            handle = f"white-{self._white_inject_seq}"
            # IP-1083 (BL-0284) — the scheduling is itself a logged White action (an `inject_admin`
            # `schedule` entry at the instant it is made), so a rewind/undo that rebuilds the
            # scheduler re-arms it from the log; no state outside the event log.
            rev = self._log_inject_admin({"handle": handle, "trigger": "time"}, "schedule", effects, when)
            self.sim.schedule(when, "inject", {"effects": effects, "inject_id": handle, "rev": rev},
                              tag=handle)
            return
        self.sim.schedule(when, "inject", {"effects": effects})
        self.sim.advance_to(when)  # apply + log immediately (so it replays through the event log)
        self.world = self.sim.world

    def _inject_effects(self, inject) -> list:
        if isinstance(inject, dict):
            return inject.get("effects", [])
        for inj in self.vignette.injects:  # look up by id
            if inj.id == inject:
                return inj.effects
        return []

    # -- reads -----------------------------------------------------------------
    def get_view(self, cell: str):
        return CellController.view(self.sim.world, cell, objectives=self.objectives().get(cell, {}))

    def get_scene(self, cell: str):
        return build_scene(self.sim.world, cell)

    def get_ric_view(self, cell: str, origin: str, chase: str | None = None,
                     target: str | None = None) -> dict:
        """IP-1300 (FR-8210/FR-8220) — live RIC-frame view, placed beside ``get_scene``.

        Implementation Task 1 (verify-before-reuse): ``build_scene()`` filters strictly on
        ``owner == cell`` with no ``"white"`` case, so ``cell="white"`` would NOT reach ground
        truth through the cell-scoped path. The White-Cell variant is therefore wired explicitly
        through ``get_godview()``'s ground-truth world (``FR-4610``) with no cell filter; every
        other cell reads only its own belief (``FR-6210``). Raises ``ValueError`` on an
        out-of-custody selection."""
        from spacesim.session import ephemeris

        if cell == "white":
            return ephemeris.live_ric_view(self.get_godview(), None, origin, chase=chase, target=target)
        return ephemeris.live_ric_view(self.sim.world, cell, origin, chase=chase, target=target)

    def get_tle(self, cell: str, object_id: str) -> dict:
        """IP-1211 (FR-7440) — quick current-epoch TLE export, wired exactly like
        ``get_ric_view``: ``"white"`` reads ground truth via ``get_godview()`` (``FR-6220``); every
        other cell exports its own satellites from their actual orbit (IP-1212, ``FR-7440`` as
        amended) and anything else only from its own Track (``FR-6210``). ``ValueError`` on
        rejection."""
        from spacesim.session import ephemeris

        if cell == "white":
            return ephemeris.quick_tle(self.get_godview(), None, object_id)
        return ephemeris.quick_tle(self.sim.world, cell, object_id)

    def _owns(self, cell: str, asset_id: str) -> bool:
        asset = self.sim.world.assets.get(asset_id)
        return asset is not None and (cell == "white" or asset.owner == cell)

    def get_telemetry(self, cell: str, asset_id: str):
        """Subsystem telemetry DB + symptom log for an own asset (fog: own assets only)."""
        if not self._owns(cell, asset_id):
            return None
        t, seed = self.sim.clock.now, self.sim._seed
        asset = self.sim.world.assets[asset_id]
        return {
            "asset": asset_id, "now": t,
            "bus_mode": asset.bus_state.mode if asset.bus_state else None,
            "subsystems": telemetry.telemetry_db(self.sim.world, asset_id, t, seed),
            "log": telemetry.subsystem_log(self.sim.world, asset_id, t, seed),
        }

    def get_series(self, cell: str, asset_id: str, param: str,
                   t0=None, t1=None, n: int = 120, nominal: bool = False):
        """One telemetry parameter over a window (default: the last hour), for the console's
        drill-down graphs and sparklines. IP-1261 (BL-0170, FR-2320 parity): each point is
        `engine/telemetry.py`'s own `sample()` on the world *as of that instant* (one forward
        replay pass via `aar.worlds_at_times`), never the live world back-dated across the
        window — so it agrees with `telemetry_export` at every shared instant. Instants are
        spaced exactly as `telemetry.series()` spaces them. Read-only."""
        from spacesim.session import aar

        if not self._owns(cell, asset_id) or param not in telemetry.PARAMS:
            return None
        now = self.sim.clock.now
        t1 = now if t1 is None else int(t1)
        t0 = max(self.ctx.start_epoch, now - 3600 * 1_000_000) if t0 is None else int(t0)
        n = max(n, 2)
        step = (t1 - t0) / (n - 1)
        times = [int(t0 + i * step) for i in range(n)]
        seed = self.sim._seed
        backwards = t1 < t0   # a caller-supplied reversed window keeps its point order
        points = []
        for t, world in aar.worlds_at_times(self, times[::-1] if backwards else times):
            s = telemetry.sample(world, asset_id, param, t, seed, nominal=nominal)
            points.append({"t": t, "value": s["value"], "status": s["status"]})
        if backwards:
            points.reverse()
        return {"asset": asset_id, "param": param, "nominal": nominal, "points": points}

    def telemetry_export(self, cell: str, asset_id: str, t1: int | str | None = None,
                         t2: int | str | None = None,
                         interval_s: float | None = None) -> list[dict] | None:
        """IP-1260 (FR-2320) — the requesting cell's telemetry for one asset over a sim-time span,
        as flat rows (one per sampled instant x parameter) for CSV export.

        Fog-scoped exactly like `get_telemetry` (``None`` unless the cell owns the asset; White sees
        any). Each value is `engine/telemetry.py`'s own `sample()` evaluated on the world *as of
        that instant* (event-log replay, the same mechanism `session/ephemeris.py` uses), so it is
        identical to what the live telemetry endpoint showed at that sim time — an `FR-4430`
        anomaly inject appears from its own onset onward, never back-dated. Span handling reuses
        `ephemeris._clamp_or_reject` / `sample_times` (Design Decision 1): a partially out-of-range
        span is clamped, a wholly out-of-range one raises ``ValueError``; omitted bounds default to
        the recorded range. Read-only: no world mutation, no RNG draw, no wall clock.
        IP-1261: the per-instant worlds come from the shared single-pass helper
        `aar.worlds_at_times` (also used by `get_series` and both ephemeris exports)."""
        from spacesim.engine.simtime import to_iso
        from spacesim.session import aar, ephemeris

        if not self._owns(cell, asset_id):
            return None
        lo, hi = ephemeris._valid_range(self)
        t1, t2 = ephemeris._clamp_or_reject(self, lo if t1 is None else t1,
                                            hi if t2 is None else t2)
        seed = self.sim._seed
        rows: list[dict] = []
        for t, world in aar.worlds_at_times(self, ephemeris.sample_times(t1, t2, interval_s)):
            utc = to_iso(t)
            for spec in telemetry.PARAMS.values():
                s = telemetry.sample(world, asset_id, spec.id, t, seed)
                rows.append({"t": t, "utc": utc, "asset": asset_id, "subsystem": spec.subsystem,
                             "param": spec.id, "value": s["value"], "unit": s["unit"],
                             "status": s["status"]})
        return rows

    def get_godview(self) -> WorldState:
        return self.sim.world

    def controller_view(self) -> dict:
        """IP-1067 (FR-4620) — ground truth plus Blue's and Red's own views for this one instant.
        Composes ``get_godview``/``get_view`` unchanged: no second fog-of-war path (ADR-0004)."""
        return {"now": self.sim.world.now,
                "truth": self.get_godview().model_dump(),
                "blue": self.get_view("blue").model_dump(),
                "red": self.get_view("red").model_dump()}

    def get_eventlog(self, since_seq: int = 0):
        return [e for e in self.sim.eventlog.entries if e.seq >= since_seq]

    def objectives(self) -> dict:
        return evaluate_objectives(self.sim.world, self.ctx)

    # -- inject handler (runs inside the deterministic event loop) -------------
    def _h_inject(self, world: WorldState, payload: dict, rng) -> None:
        # IP-1066 (FR-4450, Design Decision 4) — a cancelled or superseded event applies nothing
        # and is logged with `skipped`. Overrides are folded strictly before this instant.
        handle = payload.get("inject_id")
        if handle:
            ov = self._inject_overrides(world.now).get(handle)
            rev = payload.get("rev")
            stale = (ov is not None) if rev is None else (ov is None or ov["cancelled"] or ov["rev"] != rev)
            if stale:
                payload["skipped"] = "cancelled" if (ov is not None and ov["cancelled"]) else "superseded"
                return
        self._apply_inject_effects(world, payload.get("effects", []), rng)

    def _apply_inject_effects(self, world: WorldState, effects: list, rng) -> None:
        """IP-1062 — shared per-effect dispatch, extracted from `_h_inject`'s previous inline
        body with no behavior change for any of the eight prior effect types, so both the
        time/immediate trigger path (`_h_inject`) and the new condition-triggered path
        (`_h_condition_check`) apply effects identically.

        IP-1063 (BL-0129): an effect that fails structural validation is skipped whole — never
        raising mid-handler after earlier effects already mutated ``world`` — with one White
        message; the decision is a pure function of (world, effect), so replay matches live.
        Target-precondition misses stay silent no-ops here (IP-1062 Design Decision 2)."""
        for eff in effects:
            problem = _inject_effect_problem(world, eff, check_targets=False)
            if problem is not None:
                self._skip_inject_effect(world, eff, problem)
                continue
            kind = eff.get("type")
            if kind == "message":
                world.messages.append({"to": eff.get("to", []), "text": eff.get("text", ""), "t": world.now})
            elif kind == "reveal_asset":
                to = eff["to"]
                obj = eff["target"]
                if not any(t.owner == to and t.object == obj for t in world.tracks):
                    world.tracks.append(Track(object=obj, owner=to, last_observation=world.now,
                                              confidence=1.0, characterized=True, classification="hostile"))
            elif kind == "political_consequence":
                world.consequences.append({**eff, "t": world.now})
            elif kind == "patch_cyber_vuln":
                asset = world.assets.get(eff["target"])
                if asset is not None:
                    for v in asset.cyber_vulnerabilities:
                        if v.get("vector") == eff.get("vector"):
                            v["patched"] = True
            elif kind == "gs_outage":
                # Former future-work list §10.D.15: ground-station outage (cable cut, power loss, antenna damage).
                # The site is marked `health=degraded` so AccessProvider skips it for the inject window.
                # `restore` clears the outage; downstream effect: order validation rejects "no_window".
                asset = world.assets.get(eff["target"])
                if asset is not None and getattr(asset, "kind", "") == "ground_station":
                    asset.health = "degraded" if eff.get("restore") is not True else "nominal"
                    world.messages.append({"to": ["white", "blue", "red"],
                                           "text": f"{eff['target']}: outage {'cleared' if asset.health == 'nominal' else 'declared (' + eff.get('cause', 'unspecified') + ')'}",
                                           "t": world.now})
            elif kind == "space_weather":
                # Former future-work list §10.C.11: storm severity scales eclipse drain in advance_bus and is
                # surfaced to telemetry signatures (FSW errors climb in 'severe').
                # severity ∈ {none, minor, severe}; "clear" is an alias for none; any other value
                # is coerced to "minor" rather than rejected, so a malformed inject cannot abort a
                # running exercise (IP-1061, BL-0064 — this merges what were two divergent
                # branches, the second of which validated but was unreachable).
                # IP-1230 (ADR-0039 decisions 1/3): keys are updated, never the whole dict
                # replaced, so a severity inject keeps a declared index series and a series-only
                # inject leaves severity untouched. With neither key, today's "minor" default.
                has_series = "index_series" in eff
                sw = dict(world.space_weather)
                if "severity" in eff or not has_series:
                    sev = str(eff.get("severity", "minor"))
                    if sev == "clear":
                        sev = "none"
                    if sev not in ("none", "minor", "severe"):
                        sev = "minor"
                    sw["severity"] = sev
                    world.messages.append({"to": ["white", "blue", "red"],
                                           "text": f"Space weather: severity={sev}",
                                           "t": world.now})
                if has_series:
                    new = [{"t": world.now + int(float(e.get("offset_s", 0)) * 1_000_000),
                            **{k: float(e[k]) for k in ("f107", "kp") if k in e}}
                           for e in eff["index_series"]]
                    if new:
                        first = min(e["t"] for e in new)
                        kept = [e for e in sw.get("index_series", []) if e["t"] < first]
                        sw["index_series"] = sorted(kept + new, key=lambda e: e["t"])
                        world.messages.append({"to": ["white", "blue", "red"],
                                               "text": "Space weather: index series updated ("
                                                       + ", ".join(f"{k}={v:g}" for k, v in new[0].items() if k != "t")
                                                       + ")", "t": world.now})
                world.space_weather = sw
            elif kind == "conjunction_warning":
                # Former future-work list §2: pre-load a conjunction advisory so prop.collision_avoid
                # has something to react to. Effect carries {a, b, range_km, t_close}.
                world.conjunctions.append({"a": eff.get("a"), "b": eff.get("b"),
                                            "range_km": float(eff.get("range_km", 1.0)),
                                            "t_close": int(eff.get("t_close", world.now))})
                world.messages.append({"to": ["white", "blue"],
                                       "text": f"Conjunction warning: {eff.get('a')}↔{eff.get('b')} @ {eff.get('range_km', '?')} km",
                                       "t": world.now})
            elif kind == "spawn_debris":
                # Former future-work list §11.D.19 — inject-library debris event.  Records a new DebrisField
                # so downstream conjunction screening surfaces the elevated risk.  Region
                # is opaque to the engine; the UI / next conjunction tick consumes it.
                from spacesim.engine.effects import DebrisField, _persistence_estimate
                world.debris.append(DebrisField(
                    created_at=world.now,
                    source=str(eff.get("source", "inject")),
                    region={
                        "regime": eff.get("regime"),
                        "altitude_km": eff.get("altitude_km"),
                        "n_fragments": int(eff.get("n_fragments", 0)),
                    },
                    persistence_estimate=_persistence_estimate(eff.get("altitude_km")),
                ))
                if eff.get("message"):
                    world.messages.append({"to": ["white", "blue", "red"],
                                            "text": str(eff["message"]), "t": world.now})
            elif kind == "anomaly":
                # IP-1062 (FR-4430) — a controller-set spacecraft anomaly. Design Decision 4:
                # subsystem "bus" -> whole-bus safe mode (reuses the existing safe-mode/
                # RecoverySystem recovery loop); subsystem "telemetry" -> comms degraded (the
                # closest existing BusState field to "telemetry").
                # BL-0128 remediation: the "bus" branch previously set `bus_state.mode` directly,
                # leaving `safe_mode.active`/`cause`/`entered_at` unset — `begin_recovery` refused
                # with `not_safed` and the asset was operator-unrecoverable. Routed through
                # `engine/bus.py`'s `enter_safe_mode()`/`exit_safe_mode()` so the safe-mode state
                # is fully consistent and the existing RecoverySystem loop actually applies.
                asset = world.assets.get(eff["target"])
                if asset is not None and asset.bus_state is not None:
                    restore = eff.get("restore") is True
                    if eff.get("subsystem") == "bus":
                        if restore:
                            exit_safe_mode(asset.bus_state)
                        else:
                            cause = str(eff.get("cause", "anomaly"))
                            enter_safe_mode(asset.bus_state, world.now, cause)
                    elif eff.get("subsystem") == "telemetry":
                        asset.bus_state.comms.status = "green" if restore else "red"
                    # IP-1084 (H-1, FR-6210): White is told the controller's true cause, the owning
                    # cell the fact only, the opposing cell nothing.
                    self._notice_by_owner(
                        world, asset.owner,
                        f"{eff['target']}: anomaly {'cleared' if restore else 'declared (' + str(eff.get('cause', 'unspecified')) + ')'}",
                        f"{eff['target']}: anomaly {'cleared' if restore else 'declared'}")
            elif kind == "sensor_outage":
                # IP-1062 (FR-4430) — mirrors gs_outage's health-flag pattern for a sensor.
                sensor = world.sensors.get(eff["target"])
                if sensor is not None:
                    sensor.health = "nominal" if eff.get("restore") is True else "degraded"
                    self._notice_by_owner(
                        world, sensor.owner,
                        f"{eff['target']}: sensor outage {'cleared' if sensor.health == 'nominal' else 'declared (' + str(eff.get('cause', 'unspecified')) + ')'}",
                        f"{eff['target']}: sensor outage {'cleared' if sensor.health == 'nominal' else 'declared'}")
            elif kind == "forced_custody_loss":
                # IP-1062 (FR-4430) — a missing target is a no-op (Design Decision 2's posture),
                # never another cell's Track (world.track_for is already cell-scoped, ADR-0004).
                tr = world.track_for(eff["cell"], eff["target"])
                if tr is not None:
                    if eff.get("mode") == "drop":
                        world.tracks.remove(tr)
                    else:
                        tr.confidence = float(eff.get("degrade_to", 0.0))
                        tr.last_observation = world.now
            elif kind == "scripted_manoeuvre":
                # IP-1062 (FR-4430) — Design Decisions 1/3: resolves through the existing six
                # manoeuvre entry modes via compute_maneuver(), the same propagator call
                # OrderSystem._h_maneuver already uses, deliberately bypassing
                # asset.resources.delta_v_ms (injects are the documented plan-first bypass,
                # ADR-0005) — never checked, never deducted.
                asset = world.assets.get(eff["target"])
                if asset is not None and asset.orbit is not None:
                    from spacesim.engine.maneuver import compute_maneuver
                    try:
                        # IP-1063 (BL-0129) — compute_maneuver is pure; bad mode-specific params
                        # skip the effect before apply_impulse mutates anything.
                        result = compute_maneuver(asset.orbit, eff["mode"], eff.get("params", {}),
                                                  world.now, self.osys.prop)
                    except (ValueError, KeyError, TypeError) as exc:
                        self._skip_inject_effect(world, eff, f"scripted_manoeuvre params rejected: {exc}")
                        continue
                    import numpy as _np
                    dv = _np.asarray(result["dv"], dtype=float)
                    asset.orbit = self.osys.prop.apply_impulse(asset.orbit, dv, world.now)
                    world.messages.append({"to": ["white"],
                                           "text": f"{eff['target']}: scripted manoeuvre ({eff['mode']}), "
                                                   f"cost={result['cost']:.1f} m/s",
                                           "t": world.now})

    def _h_env_anomaly_check(self, world: WorldState, payload: dict, rng) -> None:
        """IP-1230 (FR-4440, ADR-0039 decision 8) — environment-induced anomalies.

        One seeded draw per listed asset per tick, always (so the RNG stream never depends on
        world state); fires with probability ``1 − exp(−base_rate × f_geo(Kp) × dt_days)`` through
        the existing ``anomaly`` effect. Skipped (draw still taken) when the asset is gone, has no
        bus, or — for ``subsystem: bus`` — is already in safe mode. Records ``payload["fired"]`` in
        place, as `_h_condition_check` does, so AAR shows each firing."""
        import math as _math

        from spacesim.engine.perturbations import anomaly_rate_multiplier
        block = self.vignette.environmental_anomalies or {}
        rate = float(block.get("base_rate_per_day", 0.0))
        subsystem = block.get("subsystem", "bus")
        cause = str(block.get("cause", "space_weather"))
        mult = anomaly_rate_multiplier(world.space_weather.get("index_series"), world.now)
        p = 1.0 - _math.exp(-rate * mult * (BUS_TICK_PERIOD_S / 86400.0))
        fired: list[dict] = []
        for aid in block.get("assets", []):
            draw = rng.random()
            asset = world.assets.get(aid)
            if asset is None or asset.bus_state is None:
                continue
            if subsystem == "bus" and asset.bus_state.safe_mode.active:
                continue
            if draw < p:
                self._apply_inject_effects(world, [{"type": "anomaly", "target": aid,
                                                    "subsystem": subsystem, "cause": cause}], rng)
                fired.append({"asset": aid, "p": p})
        payload["fired"] = fired

    @staticmethod
    def _notice_by_owner(world: WorldState, owner: str, white_text: str, owner_text: str) -> None:
        """IP-1084 (H-1, FR-6210) — the one addressing policy for a controller-set notice about one
        side's private asset/sensor state: White gets ``white_text`` (with the true cause), the
        owning ``blue``/``red`` cell gets ``owner_text`` (the fact, no cause), the opposing cell
        nothing; a ``neutral`` target is White only. ``CellController.view`` filters on ``to``
        unchanged. Pure in ``(world, owner, texts)``: no clock, no RNG."""
        world.messages.append({"to": ["white"], "text": white_text, "t": world.now})
        if owner in ("blue", "red"):
            world.messages.append({"to": [owner], "text": owner_text, "t": world.now})

    @staticmethod
    def _skip_inject_effect(world: WorldState, eff, problem: str) -> None:
        """IP-1063 (BL-0129) — the one White-visible trace of a skipped (invalid) inject effect."""
        kind = eff.get("type") if isinstance(eff, dict) else None
        world.messages.append({"to": ["white"], "text": f"inject effect skipped ({kind}): {problem}",
                               "t": world.now})

    def _fired_condition_inject_ids(self, before_t: int) -> set[str]:
        """IP-1062 (FR-4420) — derived from event-log history, no new WorldState field: mirrors
        `_arm_schedule`'s own time-filtered eventlog-scan pattern, safe under both live-run and
        replay since eventlog entries are strictly time-ordered immutable history.
        IP-1064 (BL-0133): one scan per tick builds the whole set (was one scan per inject)."""
        fired: set[str] = set()
        for e in self.sim.eventlog.entries:
            if e.kind == "condition_check" and e.sim_time < before_t:
                fired.update(f.get("inject_id") for f in e.payload.get("fired", []))
        return fired

    def _condition_inject_already_fired(self, inj_id: str, before_t: int) -> bool:
        return inj_id in self._fired_condition_inject_ids(before_t)

    def _h_condition_check(self, world: WorldState, payload: dict, rng) -> None:
        """IP-1062 (FR-4420) — evaluates every not-yet-fired condition-triggered inject against
        the current (replayed) WorldState. Mutates this event's own `payload` dict in place
        rather than calling `eventlog.append()` from inside the handler — `Simulation.advance_to`'s
        existing post-handler append captures this same dict, so the firing tick and evaluated
        condition are recorded with no additional/nested append (a mid-handler append would
        corrupt `_rebuild()`/`replay()`'s iteration over the entries list — see the package's
        own Risks)."""
        from spacesim.content.vignette import _evaluate_metric, _measure_metric
        fired: list[dict] = []
        already = None
        for inj in self.vignette.injects:
            trig = inj.trigger or {}
            if trig.get("type") != "condition":
                continue
            if already is None:
                already = self._fired_condition_inject_ids(world.now)  # IP-1064: once per tick
                overrides = self._inject_overrides(world.now)          # IP-1066: once per tick
            if inj.id in already:
                continue
            ov = overrides.get(inj.id)
            if ov is not None and ov["cancelled"]:
                continue
            # A condition targeting a deleted/expired asset/track/cell simply evaluates false
            # forever (Design Decision resolving BL-0095 part 1) — _evaluate_metric's own
            # existing None-handling already produces this, no new error-handling branch needed.
            if _evaluate_metric(world, self.ctx, trig.get("metric", {})):
                # IP-1064 (BL-0131) — record the measured value that decided the firing, measured
                # before the inject's own effects can change it (VR-1064 Finding 1, BL-0278).
                value = _measure_metric(world, self.ctx, trig.get("metric", {}))
                self._apply_inject_effects(world, ov["effects"] if ov is not None else inj.effects, rng)
                fired.append({"inject_id": inj.id, "value": value})
        payload["fired"] = fired
