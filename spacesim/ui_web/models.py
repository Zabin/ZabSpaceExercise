"""Request bodies for the FastAPI server (refactor A6, ``server.py`` move 2).

The pydantic models of the routes' JSON bodies and their validators. Class names are the OpenAPI
component names and validator messages are asserted by tests. Moved verbatim from ``server.py``;
it imports nothing from ``spacesim.ui_web`` except ``validation``.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, field_validator

from spacesim.ui_web.validation import _validate_id, _validate_seat


# -- request bodies ------------------------------------------------------------
class LoadRequest(BaseModel):
    vignette_id: str
    overrides: dict = {}
    seed: int = 0
    classification: str | None = None  # IP-1120 — White-Cell override; None = vignette default


class DraftRequest(BaseModel):
    title: str = "Untitled Draft"


class SaveVignetteRequest(BaseModel):
    vignette_id: str
    title: str
    classification: str | None = None
    # IP-1200 (FR-5510) — save-as-scenario, additive; default preserves IP-1173's existing
    # draft-save behavior for every existing caller.
    as_scenario: bool = False

    @field_validator("vignette_id")
    @classmethod
    def _vid_charset(cls, v: str) -> str:
        return _validate_id(v, field="SaveVignetteRequest.vignette_id")


class ParamRequest(BaseModel):
    param_id: str
    value: Any


class StepRequest(BaseModel):
    dt_sim_s: float


class TimeRequest(BaseModel):
    t: int


class UndoRequest(BaseModel):
    n: int = 1


class InjectRequest(BaseModel):
    inject: Any  # inject id (str) or {effects:[...]}
    at_sim_t: int | None = None   # former future-work list §11.D.19: optional future-dated scheduling (µs UTC)


class InjectEditRequest(BaseModel):
    """IP-1066 (FR-4450) — new effects and/or a new fire time (µs UTC) for a pending inject."""
    effects: list | None = None
    at_sim_t: int | None = None


class TleRequest(BaseModel):
    id: str
    line1: str
    line2: str
    owner: str = "blue"
    kind: str = "satellite"

    @field_validator("id")
    @classmethod
    def _id_charset(cls, v: str) -> str:
        return _validate_id(v, field="TleRequest.id")


class BulkImportRequest(BaseModel):
    """IP-1190 (FR-5220) — multi-object TLE / CCSDS OMM (KVN) bulk import, alongside (not
    replacing) ``TleRequest``'s single-object path. ``assignments`` maps each object's parsed
    ``raw_id`` to {"asset_id": ..., "owner": ..., "kind": ...}."""
    format: Literal["tle", "omm"]
    content: str
    assignments: dict[str, dict] = {}


class OrderRequest(BaseModel):
    cell: str
    actor: str
    action: str
    target: str | None = None
    params: dict = {}
    # IP-1160 (FR-3520) — the OPERATOR seat (key of the Role Assignment registry), not the console
    # seat ``cell``. Optional: omitting it skips the role-scope gate (client-asserted, LAN trust).
    seat: str | None = None

    @field_validator("seat")
    @classmethod
    def _seat_charset(cls, v: str | None) -> str | None:
        return _validate_seat(v, field="OrderRequest.seat")

    @field_validator("actor")
    @classmethod
    def _actor_charset(cls, v: str) -> str:
        # Allow "auto" as the sentinel for sensor-auto-select.
        if v == "auto":
            return v
        return _validate_id(v, field="OrderRequest.actor")

    @field_validator("target")
    @classmethod
    def _target_charset(cls, v: str | None) -> str | None:
        if v is None or v == "":
            return v
        return _validate_id(v, field="OrderRequest.target")


class CancelRequest(BaseModel):
    cell: str
    order_id: str


class GateDecisionRequest(BaseModel):
    """IP-1270 (FR-3430) — cell is the caller's own seat (must match the gate's required_role)."""
    cell: str
    order_id: str
    approve: bool


class RoeChangeRequest(BaseModel):
    """IP-1270 (FR-3440) — cell is the caller's own seat (must be "white"); target_cell is the
    cell the ROE flag applies to."""
    cell: str
    target_cell: str
    flag: str
    value: bool


class PlaybackStartRequest(BaseModel):
    """IP-1280 (FR-7330) — viewpoint is "truth" or a cell that participated in the recorded
    exercise."""
    viewpoint: str = "truth"
    speed: float = 1.0


class PlaybackAdvanceRequest(BaseModel):
    dt_s: float


class PlaybackViewpointRequest(BaseModel):
    viewpoint: str


class PlaybackSpeedRequest(BaseModel):
    speed: float


class ManeuverComputeRequest(BaseModel):
    cell: str
    actor: str
    mode: str          # eci | lvlh | finite_burn | target_coe | hohmann | plane_change
    params: dict = {}


class JamComputeRequest(BaseModel):
    cell: str
    actor: str
    params: dict = {}    # modulation, power_w, bandwidth_hz, victim_bandwidth_hz, success_prob


class EngageComputeRequest(BaseModel):
    cell: str
    actor: str
    target: str
    params: dict = {}   # success_prob, salvo_n, interceptor_dv_ms


class CyberComputeRequest(BaseModel):
    cell: str
    actor: str
    target: str
    params: dict = {}   # vector, payload, dwell_s, persistence_h


class SigintComputeRequest(BaseModel):
    cell: str
    actor: str
    params: dict = {}   # band, intercept_mode, dwell_s, n_collectors


class RecoveryRequest(BaseModel):
    via: str


class SSNRequestBody(BaseModel):
    intent: str
    target: str
    regime: str
    priority: str = "priority"


class ClockRequest(BaseModel):
    """Server-authoritative real-time clock control (multiplayer)."""
    running: bool
    rate: float = 1.0


class ObserverViewRequest(BaseModel):
    """IP-1130 — cell is the caller's own seat (must be "white"); designation is "godview" or a
    cell name (the view the Observer seat will be served)."""
    cell: str
    designation: str


class RoleAssignmentRequest(BaseModel):
    """IP-1151 — cell is the caller's own seat (must be "white"); binds seat to
    {asset_or_constellation, role} against the vignette's declared roles_needed."""
    cell: str
    seat: str
    asset_or_constellation: str
    role: str = "both"

    @field_validator("seat")
    @classmethod
    def _seat_charset(cls, v: str) -> str:
        return _validate_seat(v, field="RoleAssignmentRequest.seat")


class SSNCancelBody(BaseModel):
    request_id: str


class GroundAssetRequest(BaseModel):
    """IP-1174 (FR-5140) — lat/long asset entry, the ground-based sibling of ``TleRequest``.
    BL-0125 remediation: ``owner`` shares ``Asset``'s own vocabulary (blue/red/neutral) instead of
    an unconstrained ``str``, so a malformed owner rejects at the request-schema level (422)
    rather than reaching ``Asset(...)`` unvalidated."""
    id: str
    lat_deg: float
    lon_deg: float
    owner: Literal["blue", "red", "neutral"] = "blue"
    kind: str = "ground_station"

    @field_validator("id")
    @classmethod
    def _id_charset(cls, v: str) -> str:
        return _validate_id(v, field="GroundAssetRequest.id")

    @field_validator("lat_deg")
    @classmethod
    def _lat_range(cls, v: float) -> float:
        """BL-0124 remediation — reject an out-of-range latitude (e.g. 999) at the request
        schema level instead of silently storing it."""
        if not -90.0 <= v <= 90.0:
            raise ValueError(f"lat_deg must be in [-90, 90], got {v}")
        return v

    @field_validator("lon_deg")
    @classmethod
    def _lon_range(cls, v: float) -> float:
        if not -180.0 <= v <= 180.0:
            raise ValueError(f"lon_deg must be in [-180, 180], got {v}")
        return v


class CreatorStateRequest(BaseModel):
    """IP-1174 (FR-5120) — the JSON view's write: a full replacement asset list."""
    assets: list[dict]


class CreatorAssetPatchRequest(BaseModel):
    """IP-1174 (FR-5150) — the asset menu's edit operation; any subset of Asset's own fields."""
    patch: dict


class SeatDeclarationRequest(BaseModel):
    """IP-1174 (FR-5160) — seat-count declaration, one cell at a time. ``cell`` here is the
    *target* cell the seats are declared for (white/blue/red) — the caller's own identity is
    carried separately, as the query-param ``cell`` every other mutating route already uses
    (see ``declare_seats`` below; this remediation closes BL-0123)."""
    cell: str
    count: int

