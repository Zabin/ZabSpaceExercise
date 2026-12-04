"""Deterministic simulation core.

Hard invariants (enforced by ``spacesim/tests/test_import_guard.py``):
  * No imports of UI, session, or transport code.
  * No wall-clock reads (``datetime.now``/``utcnow``, ``time.time`` ...); only the sim clock.
  * No global RNG; all randomness flows through ``SeededRng`` (``rng.py``).
"""

from spacesim.engine.access import (
    COMMAND_UPLINK,
    ISL_LINK,
    JAM_FOOTPRINT,
    RPO_PROXIMITY,
    SENSOR_OBSERVATION,
    TELEMETRY_DOWNLINK,
    WEAPON_ENGAGEMENT,
    AccessConfig,
    AccessProvider,
    AccessWindow,
    Scene,
)
from spacesim.engine.bus import (
    BusState,
    PayloadState,
    advance_bus,
    bus_view,
    can_collect,
    downlink_storage,
    enter_safe_mode,
    exit_safe_mode,
    overall_status,
    payload_available,
    refresh_ground_view,
)
from spacesim.engine.busmodel import BusSystem
from spacesim.engine.clock import Scheduler, SimClock
from spacesim.engine.custody import WEAPONS_QUALITY_THRESHOLD, Track, observe
from spacesim.engine.effects import (
    ActiveEffect,
    DebrisField,
    EffectInstance,
    EffectOutcome,
    ModerateEffectResolver,
    is_link_denied,
)
from spacesim.engine.entities import Asset, AssetResources, GroundSite, Sensor
from spacesim.engine.eventlog import EventLog, EventLogEntry, Snapshot
from spacesim.engine.geometry import ECIState, GeoPoint
from spacesim.engine.orbit import OrbitState
from spacesim.engine.orders import Order, OrderSystem, scene_from_world
from spacesim.engine.propagator import ModeratePropagator, Propagator
from spacesim.engine.recovery import RecoverySystem
from spacesim.engine.rng import SeededRng
from spacesim.engine.simulation import SavedSession, Simulation
from spacesim.engine.world import WorldState

__all__ = [
    "COMMAND_UPLINK",
    "ISL_LINK",
    "JAM_FOOTPRINT",
    "RPO_PROXIMITY",
    "SENSOR_OBSERVATION",
    "TELEMETRY_DOWNLINK",
    "WEAPONS_QUALITY_THRESHOLD",
    "WEAPON_ENGAGEMENT",
    "AccessConfig",
    "AccessProvider",
    "AccessWindow",
    "ActiveEffect",
    "Asset",
    "AssetResources",
    "BusState",
    "BusSystem",
    "DebrisField",
    "ECIState",
    "EffectInstance",
    "EffectOutcome",
    "EventLog",
    "EventLogEntry",
    "GeoPoint",
    "GroundSite",
    "ModerateEffectResolver",
    "ModeratePropagator",
    "OrbitState",
    "Order",
    "OrderSystem",
    "PayloadState",
    "Propagator",
    "RecoverySystem",
    "SavedSession",
    "Scene",
    "Scheduler",
    "SeededRng",
    "Sensor",
    "SimClock",
    "Simulation",
    "Snapshot",
    "Track",
    "WorldState",
    "advance_bus",
    "bus_view",
    "can_collect",
    "downlink_storage",
    "enter_safe_mode",
    "exit_safe_mode",
    "is_link_denied",
    "observe",
    "overall_status",
    "payload_available",
    "refresh_ground_view",
    "scene_from_world",
]
