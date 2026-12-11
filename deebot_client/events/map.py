"""Map event module."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum, unique
from typing import TYPE_CHECKING, Any

from deebot_client.events import Event

if TYPE_CHECKING:
    from datetime import datetime

    from deebot_client.map import WifiSignalGrid
    from deebot_client.rs.map import PositionType, RotationAngle


@dataclass(frozen=True)
class Position:
    """Position representation."""

    type: PositionType
    x: int
    y: int
    a: int


@dataclass(frozen=True)
class PositionsEvent(Event):
    """Position event representation."""

    positions: list[Position]


@dataclass(frozen=True)
class GpsPositionEvent(Event):
    """GPS position event representation."""

    longitude: float
    latitude: float


@dataclass(frozen=True)
class MapTraceEvent(Event):
    """Map trace event representation."""

    start: int
    total: int
    data: str


@dataclass(frozen=True)
class MapGridEvent(Event):
    """Native provisional map grid or indexed grid fragment."""

    data: dict[str, Any]


@dataclass(frozen=True)
class WifiSignalGridEvent(Event):
    """Decoded native Wi-Fi coverage, separate from the occupancy map."""

    grid: WifiSignalGrid


@dataclass(frozen=True)
class MapInfoEvent(Event):
    """Map info event representation."""

    map_id: str
    info: str


@dataclass(frozen=True)
class MajorMapEvent(Event):
    """Major map event."""

    map_id: str
    values: list[int]
    requested: bool = field(kw_only=True)


@dataclass(frozen=True)
class MinorMapEvent(Event):
    """Minor map event."""

    index: int
    value: str


@unique
class MapSetType(StrEnum):
    """Map set type enum."""

    ROOMS = "ar"
    VIRTUAL_WALLS = "vw"
    NO_MOP_ZONES = "mw"

    @classmethod
    def has_value(cls, value: Any) -> bool:
        """Check if value exists."""
        return value in cls._value2member_map_


@unique
class MapFeatureType(StrEnum):
    """Additional native map subset types."""

    CARPET = "ct"
    FULL_CARPET = "fc"
    PET_AREA = "pc"
    DOOR_SILL = "ds"
    GLASS_DOOR = "gd"
    RAMP = "ra"
    LOW_SPACE = "na"


@dataclass(frozen=True)
class MapSetV2DetailsEvent(Event):
    """Native subset records, including properties not used by the renderer."""

    map_id: str
    type: MapSetType | MapFeatureType
    subsets: list[list[Any]]


@dataclass(frozen=True)
class RobotMapStateEvent(Event):
    """Native map construction, expansion and relocation state."""

    data: dict[str, Any]


@dataclass(frozen=True)
class AIMapEvent(Event):
    """Native AI map records, before application display filtering."""

    map_id: str
    clean_id: str | None
    points: list[dict[str, Any]]


@dataclass(frozen=True)
class MopPositionEvent(Event):
    """Native mop position outline in robot coordinates."""

    map_id: str
    value: str


@dataclass(frozen=True)
class MapPointEvent(Event):
    """Native saved patrol points in robot coordinates."""

    map_id: str
    points: list[dict[str, Any]]


@dataclass(frozen=True)
class FurnitureEvent(Event):
    """Native furniture records for a map."""

    map_id: str
    info: list[dict[str, Any]]


@dataclass(frozen=True)
class MapSetEvent(Event):
    """Map set event."""

    type: MapSetType
    subsets: list[int]
    map_id: str


@dataclass(frozen=True)
class MapSubsetEvent(Event):
    """Map subset event."""

    id: int
    type: MapSetType
    coordinates: str
    name: str | None = None


@dataclass(frozen=True)
class Map:
    """Map representation."""

    id: str
    name: str
    using: bool
    built: bool
    angle: RotationAngle


@dataclass(frozen=True)
class CachedMapInfoEvent(Event):
    """Cached map info event."""

    maps: set[Map]


@dataclass(frozen=True)
class CachedMapDetailsEvent(Event):
    """Native cached map metadata, including backup and user selection."""

    info: list[dict[str, Any]]
    enable: int | None = None


@dataclass(frozen=True)
class RealtimeAreasEvent(Event):
    """Realtime area outlines for a map."""

    map_id: str
    info: list[str]


@dataclass(frozen=True)
class MapChangedEvent(Event):
    """Map changed event."""

    when: datetime
