"""Effects model and the five-D resolver (``03-counterspace-taxonomy.md``; GDS-04 §1.8).

Every offensive action resolves to one of the five D's — deceive / disrupt / deny / degrade /
destroy — via a probabilistic, seeded-RNG resolver (so outcomes are reproducible under replay).
The resolver is the third fidelity seam: the moderate model rolls success against a per-effect
probability modulated by target posture/defenses, then applies the world changes (health for
destroy/degrade, an active reversible denial for deny/disrupt/deceive) and emits side effects
(debris + political consequence for kinetic strikes, attribution signals, resource consumption).

Design decisions (recorded in the retired root decision log, which has no successor): effect success is **probabilistic**; "kinetic" is an explicit
flag on the instance; reversible link effects carry a window/persistence span.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal, Protocol

from pydantic import BaseModel, Field

from spacesim.engine.bus import enter_safe_mode
from spacesim.engine.rng import SeededRng

# WorldState is referenced only in annotations and via duck-typed attribute access at runtime, so
# it must NOT be imported at module load (world.py holds these effect models — that would cycle).
# The TYPE_CHECKING import keeps type-checkers/linters happy without a runtime dependency.
if TYPE_CHECKING:
    from spacesim.engine.world import WorldState

Outcome = Literal["deceive", "disrupt", "deny", "degrade", "destroy", "safe_mode", "spoof", "none"]
Category = Literal["direct_ascent", "co_orbital", "electronic_warfare", "directed_energy", "cyber"]

REVERSIBLE_LINK_OUTCOMES = {"deceive", "disrupt", "deny", "spoof"}


class EffectInstance(BaseModel):
    template: str = ""
    category: Category = "electronic_warfare"
    segment: Literal["orbital", "link", "terrestrial"] = "link"
    actor: str = ""
    target: str = ""
    reversible: bool = True
    kinetic: bool = False
    debris_risk: Literal["none", "low", "high"] = "none"
    attribution: Literal["overt", "ambiguous", "covert"] = "ambiguous"
    escalation_weight: int = 0
    requires: str = "none"            # gating access channel (none for cyber)
    intended_outcome: Outcome = "deny"
    link_target: Literal["uplink", "downlink", "crosslink"] = "downlink"  # jam scope (AUDIT-2026-06-COMMANDS.md §N9)

    # Resolution inputs:
    success_prob: float = 0.9             # base probability / base susceptibility for safe_mode
    access_vector: str | None = None   # cyber: which modeled vulnerability
    persistence_s: float = 0.0            # reversible duration when no window span is given
    window_start: int | None = None    # filled by the order layer from the access window
    window_end: int | None = None
    # Safe-mode inducement (formulas defined only in this module and recovery.py; GDS-05 FR-B5); only read when intended_outcome=safe_mode:
    sm_susceptibility: float = 1.0        # White-Cell master dial multiplier
    persistence_bonus: float = 1.0        # sustained vs. one-shot attempt
    # IP-1290 (FR-1450) — the issuing order's action type (jam/engage/cyber/...), additive; used
    # only to look up a declared per-effect-class detectability override. None for any effect
    # instance built before this package (e.g. direct EffectInstance() construction in tests).
    order_action_type: str | None = None


class EffectOutcome(BaseModel):
    achieved_outcome: Outcome
    success: bool
    side_effects: list[dict] = Field(default_factory=list)


class ActiveEffect(BaseModel):
    target: str
    outcome: Outcome
    start: int
    end: int
    reversible: bool = True
    attribution: str = "ambiguous"
    category: str = ""    # effect category (electronic_warfare/cyber/directed_energy/...) for diagnostics
    template: str = ""
    link_target: Literal["uplink", "downlink", "crosslink"] = "downlink"  # jam scope (§N9)


class DebrisField(BaseModel):
    created_at: int
    source: str
    region: dict = Field(default_factory=dict)
    # IP-1240 (FR-1430) — a coarse, display-only estimate; never consulted by Access Window
    # computation or conjunction-screening, per FS-124's own Scope boundary.
    persistence_estimate: str | None = None


def _persistence_estimate(altitude_km: float | None) -> str | None:
    """IP-1240 (FR-1430) — a coarse debris-persistence estimate by altitude, grounded in `R117`
    v1.2 §3.1's banded real-world figures (Alfriend & Lewis): below ~300-400km, drag-dominated
    decay is weeks-to-months; 600-1000km stretches to years-decades; above ~900km, small-debris
    lifetimes can extend to centuries. A pure function of already-computed state — never consulted
    by Access Window computation or conjunction-screening (FS-124 Scope boundary)."""
    if altitude_km is None:
        return None
    if altitude_km < 400.0:
        return "weeks_to_months"
    if altitude_km < 900.0:
        return "years_to_decades"
    return "centuries"


class EffectResolver(Protocol):
    def resolve(self, effect: EffectInstance, world: WorldState, rng: SeededRng) -> EffectOutcome: ...


_POSTURE_FACTOR = {"low": 1.25, "medium": 1.0, "high": 0.6}

# Audit 2026-06 (Commands) §C1 — defender-side modifiers wired into the Pₛ/Pₖ math so
# that defensive verbs actually defend. Magnitudes sourced from the realism research:
#   - protected-waveform processing gain typically 20-30 dB → 0.4× residual jam success
#     when frequency_hop is engaged (`docs/research/05-mission-types-and-counters.md`
#     §5 SATCOM; Milstar/AEHF nulling antennas + frequency hopping).
#   - SATCOM payload mitigation (filter/notch/user-shift) scales 0..0.8; full mitigation
#     leaves 0.2 of the original jam residual.
#   - Target maneuver during DA-ASAT fly-out is the dominant defensive modifier
#     (`docs/research/05` §14 / open-source ASAT test record); evasion-active during
#     engage drops kinetic Pₖ to 0.4 of base.
_FREQ_HOP_RESIDUAL = 0.4
_EVASION_RESIDUAL = 0.4


class ModerateEffectResolver:
    def __init__(self, detectability_config: list[dict] | None = None) -> None:
        # IP-1290 (FR-1450) — vignette-declared per-effect-class detectability/attribution-
        # difficulty overrides, keyed by IP-1270's shared enumeration (order action type ×
        # five-D's reversibility category). Additive/optional: absent (default []) reproduces
        # FR-1410's existing single fixed attribution-confidence setting exactly.
        self.detectability_config = detectability_config or []

    def _class_confidence(self, action_type: str | None, category: str) -> float | None:
        for rule in self.detectability_config:
            rt, rc = rule.get("action_type"), rule.get("reversibility_category")
            if rt is not None and rt != action_type:
                continue
            if rc is not None and rc != category:
                continue
            return float(rule["confidence"])
        return None

    def resolve(self, effect: EffectInstance, world: WorldState, rng: SeededRng) -> EffectOutcome:
        target = world.assets.get(effect.target)
        if target is not None and target.health == "destroyed":
            return EffectOutcome(achieved_outcome="none", success=False)

        p = self._effective_probability(effect, world)
        if effect.intended_outcome == "safe_mode":
            # §6.1 susceptibility: base × WC dial × (1 − hardening) × persistence, clamped.
            hardening = float(getattr(target, "hardening", 0.0)) if target is not None else 0.0
            if target is not None and target.payload_state is not None and target.payload_state.hardened:
                hardening = min(1.0, hardening + 0.5)     # def.harden operator-commanded boost
            p = min(0.98, p * effect.sm_susceptibility * (1.0 - hardening) * effect.persistence_bonus)
        # Draw first (keeps the RNG sequence stable regardless of branch), then branch.
        roll = rng.random()
        success = roll < p

        side: list[dict] = []
        if not success:
            if effect.attribution != "covert":
                side.append({"type": "attribution_signal", "to": _victim_cell(world, effect), "confidence": 0.2})
            return EffectOutcome(achieved_outcome="none", success=False, side_effects=side)

        achieved = effect.intended_outcome
        start = effect.window_start if effect.window_start is not None else world.now
        end = effect.window_end if effect.window_end is not None else int(start + effect.persistence_s * 1_000_000)

        if achieved == "destroy":
            if target is not None:
                target.health = "destroyed"
            if effect.kinetic and effect.debris_risk != "none":
                altitude_km = None
                if target is not None and target.orbit is not None:
                    from spacesim.engine.geometry import R_EARTH_EQ
                    altitude_km = (target.orbit.a_m - R_EARTH_EQ) / 1000.0
                world.debris.append(
                    DebrisField(created_at=world.now, source=effect.actor, region={"about": effect.target},
                               persistence_estimate=_persistence_estimate(altitude_km))
                )
                severity = "high" if (effect.escalation_weight >= 7 or effect.debris_risk == "high") else "medium"
                side.append({"type": "political_consequence", "severity": severity, "cause": effect.template})
        elif achieved == "degrade":
            if target is not None:
                target.health = "degraded"
        elif achieved == "safe_mode":
            if target is not None and target.bus_state is not None:
                cause = "cyber" if effect.category == "cyber" else "ew" if effect.category == "electronic_warfare" else "bus_stress"
                enter_safe_mode(target.bus_state, world.now, cause)
        elif achieved in REVERSIBLE_LINK_OUTCOMES:
            world.active_effects.append(
                ActiveEffect(
                    target=effect.target,
                    outcome=achieved,
                    start=start,
                    end=end,
                    reversible=True,
                    attribution=effect.attribution,
                    category=effect.category,
                    template=effect.template,
                    link_target=effect.link_target,
                )
            )
            # Former future-work list §10.D.16 — denying a CIVILIAN link raises a political consequence.
            if target is not None and getattr(target, "civilian", False) and achieved in {"deny", "disrupt", "spoof"}:
                side.append({"type": "political_consequence", "severity": "medium",
                             "cause": f"civilian_collateral_{effect.template}", "target": effect.target})

        # IP-1290 (FR-1450) — a declared per-effect-class override takes precedence over the
        # fixed attribution-confidence table; falls back to it when the class is undeclared.
        override = self._class_confidence(effect.order_action_type, achieved)
        conf = override if override is not None else {"overt": 0.95, "ambiguous": 0.5, "covert": 0.15}[effect.attribution]
        side.append({"type": "attribution_signal", "to": _victim_cell(world, effect), "confidence": conf})
        return EffectOutcome(achieved_outcome=achieved, success=True, side_effects=side)

    def _effective_probability(self, effect: EffectInstance, world: WorldState) -> float:
        p = effect.success_prob
        target = world.assets.get(effect.target)

        if effect.category == "cyber" and target is not None:
            for vuln in target.cyber_vulnerabilities:
                if vuln.get("vector") == effect.access_vector:
                    if vuln.get("patched"):
                        return 0.0  # patched vulnerability: the access vector is closed
                    break
            else:
                if effect.access_vector is not None:
                    return 0.0  # no matching access vector → no foothold
            p *= _POSTURE_FACTOR.get(getattr(target, "cyber_posture", "medium"), 1.0)

        # Audit 2026-06 §C1 — defender-side modifiers. Without these the trainee's
        # frequency-hop / user-shift / evasion burns only change the telemetry display
        # while the resolver's roll basis stays at the attacker's number.
        if effect.category == "electronic_warfare" and target is not None:
            bus = target.bus_state
            if bus is not None and bus.comms.freq_hopping:
                p *= _FREQ_HOP_RESIDUAL
            payload = target.payload_state
            if payload is not None and payload.interference_mitigation > 0.0:
                p *= max(0.0, 1.0 - min(1.0, payload.interference_mitigation))
        elif effect.kinetic and target is not None:
            payload = target.payload_state
            if payload is not None and payload.evasion_active:
                p *= _EVASION_RESIDUAL

        return max(0.0, min(1.0, p))


def _victim_cell(world: WorldState, effect: EffectInstance) -> str:
    target = world.assets.get(effect.target)
    return target.owner if target is not None else "unknown"


def is_link_denied(world: WorldState, target_id: str, t: int, link: str | None = None) -> bool:
    """``link`` scopes the check to a single channel (``uplink``/``downlink``/``crosslink``);
    omitted, it matches any jammed link — back-compat for callers that predate §N9 scoping.
    """
    return any(
        ae.target == target_id and ae.outcome in {"deny", "disrupt"} and ae.start <= t <= ae.end
        and (link is None or ae.link_target == link)
        for ae in world.active_effects
    )


def is_link_spoofed(world: WorldState, target_id: str, t: int) -> bool:
    """Former future-work list §10.C.14 — distinct from is_link_denied: the link stays up but the
    content (GPS fix, SATCOM uplink) is corrupt. Telemetry shows nominal RX power but
    an integrity flag goes red. The operator must detect spoofing through the integrity
    signal, not through link-loss symptoms.
    """
    return any(
        ae.target == target_id and ae.outcome == "spoof" and ae.start <= t <= ae.end
        for ae in world.active_effects
    )
