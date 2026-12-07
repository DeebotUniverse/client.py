"""Events module."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum, StrEnum, unique
from typing import TYPE_CHECKING, Any

from deebot_client.util.enum import StrEnumWithXml

from . import auto_empty, mop_auto_wash_frequency, station, water_info
from .auto_empty import AutoEmptyEvent
from .base import Event
from .efficiency_mode import EfficiencyMode, EfficiencyModeEvent
from .fan_speed import FanSpeedEvent, FanSpeedLevel
from .map import (
    CachedMapInfoEvent,
    GpsPositionEvent,
    MajorMapEvent,
    MapChangedEvent,
    MapInfoEvent,
    MapSetEvent,
    MapSetType,
    MapSubsetEvent,
    MapTraceEvent,
    MinorMapEvent,
    Position,
    PositionsEvent,
)
from .network import NetworkInfoEvent
from .quick_command import RoomCleaningParameters
from .station import StationEvent
from .work_mode import WorkMode, WorkModeEvent

if TYPE_CHECKING:
    from deebot_client.models import Room, State

__all__ = [
    "AutoEmptyEvent",
    "BatteryEvent",
    "CachedMapInfoEvent",
    "CleanJobStatus",
    "CleanLogEntry",
    "EfficiencyMode",
    "EfficiencyModeEvent",
    "Event",
    "FanSpeedEvent",
    "FanSpeedLevel",
    "FirmwareEvent",
    "GpsPositionEvent",
    "MajorMapEvent",
    "MapChangedEvent",
    "MapInfoEvent",
    "MapSetEvent",
    "MapSetType",
    "MapSubsetEvent",
    "MapTraceEvent",
    "MinorMapEvent",
    "NetworkInfoEvent",
    "Position",
    "PositionsEvent",
    "StationEvent",
    "SweepModeEvent",
    "WorkMode",
    "WorkModeEvent",
    "auto_empty",
    "mop_auto_wash_frequency",
    "station",
    "water_info",
]


@dataclass(frozen=True)
class BatteryEvent(Event):
    """Battery event representation."""

    value: int


@unique
class CleanJobStatus(IntEnum):
    """Enum of the different clean job status."""

    NO_STATUS = -2
    CLEANING = -1
    # below the identified stop_reason values
    FINISHED = 1
    MANUALLY_STOPPED = 2
    FINISHED_WITH_WARNINGS = 3


@dataclass(frozen=True)
class CleanLogEntry:
    """Clean log entry representation."""

    timestamp: int
    image_url: str
    type: str
    area: int
    stop_reason: CleanJobStatus
    duration: int  # in seconds


@dataclass(frozen=True)
class CleanLogEvent(Event):
    """Clean log event representation."""

    logs: list[CleanLogEntry]


@dataclass(frozen=True)
class AudioCallEvent(Event):
    """State of the native audio call."""

    state: int
    client_id: str | None


@dataclass(frozen=True)
class LiveLaunchPwdStateEvent(Event):
    """Video access configuration, excluding password material."""

    enable: int | None
    state: int | None
    has_pwd: int | None


@dataclass(frozen=True)
class MatterFabricEvent(Event):
    """Native Matter fabric list."""

    fabrics: list[dict[str, Any]]


@dataclass(frozen=True)
class MatterPairingEvent(Event):
    """Native commissioning status, without pairing credentials."""

    start_result: int | None
    total_time: int | None
    left_time: int | None


@dataclass(frozen=True)
class ModuleDetailEvent(Event):
    """Native module diagnostic response."""

    data: dict[str, Any]


@dataclass(frozen=True)
class DebugMessageEvent(Event):
    """Native diagnostic message."""

    value: str


@dataclass(frozen=True)
class DisplayStatsEvent(Event):
    """Native demonstration counters, independent of cleaning statistics."""

    data: dict[str, Any]


@dataclass(frozen=True)
class BeginnerGuideEvent(Event):
    """Native first-configuration guide state."""

    data: dict[str, Any]


@dataclass(frozen=True)
class VoicePackageEvent(Event):
    """Native voice package and download state."""

    data: dict[str, Any]


@dataclass(frozen=True)
class CleanInfoEvent(Event):
    """Native cleaning mission content and state."""

    data: dict[str, Any]


@dataclass(frozen=True)
class BreakPointStatusEvent(Event):
    """Native continuous cleaning status, distinct from its setting."""

    status: int


@dataclass(frozen=True)
class CleanRecordEvent(Event):
    """Native local cleaning records, not cloud reports."""

    records: list[dict[str, Any]]


@dataclass(frozen=True)
class CleaningScenario:
    """A native saved cleaning scenario."""

    id: str
    name: str
    valid: bool
    definition: str | None

    @property
    def rooms(self) -> list[RoomCleaningParameters] | None:
        """Return room settings only for exactly representable definitions."""
        if not self.definition:
            return None
        try:
            rooms = [
                RoomCleaningParameters.from_target(value)
                for value in self.definition.split(";")
            ]
        except ValueError:
            return None
        return rooms if len({room.room_id for room in rooms}) == len(rooms) else None


@dataclass(frozen=True)
class CleaningScenarioMap:
    """Saved scenarios grouped by their native map."""

    id: str
    scenarios: list[CleaningScenario]


@dataclass(frozen=True)
class QuickCommandEvent(Event):
    """Native quick command lists grouped by map."""

    maps: list[dict[str, Any]]

    @classmethod
    def from_response(cls, response: dict[str, Any]) -> QuickCommandEvent:
        """Decode a fresh successful scenario read, never a cached event."""
        envelope = response.get("resp", response)
        body = envelope.get("body") if isinstance(envelope, dict) else None
        if (
            response.get("ret") != "ok"
            or not isinstance(body, dict)
            or type(body.get("code")) is not int
            or body["code"] != 0
            or not isinstance(maps := body.get("data"), list)
        ):
            raise ValueError("Invalid scenario response")
        return cls(maps)

    @property
    def scenario_maps(self) -> list[CleaningScenarioMap]:
        """Project scenario identities, validity and opaque definitions."""
        result: list[CleaningScenarioMap] = []
        map_ids: set[str] = set()
        ids: set[str] = set()
        for group in self.maps:
            if (
                not isinstance(group, dict)
                or not isinstance(mid := group.get("mid"), str)
                or not mid
                or mid in map_ids
                or not isinstance(items := group.get("array"), list)
            ):
                raise ValueError("Invalid scenario map")
            map_ids.add(mid)
            scenarios: list[CleaningScenario] = []
            for item in items:
                if (
                    not isinstance(item, dict)
                    or not isinstance(qcid := item.get("qcid"), str)
                    or not qcid
                    or qcid in ids
                    or item.get("mid", mid) != mid
                    or type(item.get("type")) is not int
                ):
                    raise ValueError("Invalid scenario identifier")
                ids.add(qcid)
                name = item.get("name")
                if not isinstance(name, str) or not name:
                    raise ValueError("Invalid scenario name")
                definition = item.get("content")
                scenarios.append(
                    CleaningScenario(
                        qcid,
                        name,
                        item["type"] == 1
                        and type(item.get("state")) is int
                        and item["state"] == 0,
                        definition if isinstance(definition, str) else None,
                    )
                )
            result.append(CleaningScenarioMap(mid, scenarios))
        return result


@dataclass(frozen=True)
class CleanTaskQueueEvent(Event):
    """Native ordered cleaning task queue."""

    queue: list[dict[str, Any]]


@dataclass(frozen=True)
class ScheduleEvent(Event):
    """Native schedule list."""

    schedules: list[dict[str, Any]]


@dataclass(frozen=True)
class NextScheduleEvent(Event):
    """Upcoming native schedules."""

    schedules: list[dict[str, Any]]


@dataclass(frozen=True)
class TimeZoneEvent(Event):
    """Native time-zone information."""

    code: str
    offset: int | None
    reset: bool | None


@dataclass(frozen=True)
class CleanCountEvent(Event):
    """Clean count event representation."""

    count: int


@dataclass(frozen=True)
class CustomCommandEvent(Event):
    """Custom command event representation."""

    name: str
    response: dict[str, Any]


@dataclass(frozen=True)
class ErrorCodesEvent(Event):
    """Complete native error code list."""

    codes: tuple[int, ...]


@dataclass(frozen=True)
class ErrorEvent(Event):
    """Error event representation."""

    code: int
    description: str | None


@unique
class LifeSpan(StrEnumWithXml):
    """Enum class for all possible life span components."""

    AIR_FRESHENER = "dModule", "DModule"
    BLADE = "blade", "Blade"
    BRUSH = "brush", "Brush"
    CLEANING_FLUID = "autoWater_cleaningFluid", "AutoWater_cleaningFluid"
    CLEANING_SOLUTION = "cleaningSolution", "CleaningSolution"
    DUST_BAG = "dustBag", "DustBag"
    DUST_BUCKET = "dustBucket", "DustBucket"
    DUST_CASE_HEAP = "dustCaseHeap", "DustCaseHeap"
    DUST_CONTAINER_FILTER = "dustContainerFilter", "DustContainerFilter"
    FILTER = "heap", "Heap"
    HAND_FILTER = "handFilter", "HandFilter"
    HEAVY_DUTY_CLEANING_SOLUTION = (
        "heavyDutyCleaningSolution",
        "HeavyDutyCleaningSolution",
    )
    HUMIDIFY = "humidify", "Humidify"
    HUMIDIFY_MAINTENANCE = "wbCare", "WbCare"
    LENS_BRUSH = "lensBrush", "LensBrush"
    MOP_WASHING_TRAY = "mopWashingTray", "mopWashingTray"
    ROUND_MOP = "roundMop", "RoundMop"
    SEWAGE_BOX = "sewageBox", "SewageBox"
    SIDE_BRUSH = "sideBrush", "SideBrush"
    STATION_FILTER = "spHeap", "SpHeap"
    STRAINER = "strainer", "Strainer"
    TRIMMER_BRUSH = "trimmerBrush", "TrimmerBrush"
    UNIT_CARE = "unitCare", "UnitCare"
    UV_SANITIZER = "uv", "Uv"
    WATER_SINK = "waterSink", "WaterSink"
    WEED_ROPE = "weedRope", "WeedRope"


class JsonLifeSpan(StrEnum):
    """Additional life span components with no established XML equivalent."""

    BRUSH_COVER = "brushCover"
    REPLACEABLE_MOP_WASHING_TRAY = "replaceableMopWashingTray"


@dataclass(frozen=True)
class LifeSpanEvent(Event):
    """Life span event representation."""

    type: LifeSpan | JsonLifeSpan
    percent: float
    remaining: int  # in minutes


@dataclass(frozen=True)
class RoomsEvent(Event):
    """Room event representation."""

    map_id: str
    rooms: list[Room]


@dataclass(frozen=True)
class StatsEvent(Event):
    """Stats event representation."""

    area: int | None
    time: int | None
    type: str | None


@dataclass(frozen=True)
class ReportStatsEvent(StatsEvent):
    """Report stats event representation."""

    cleaning_id: str
    status: CleanJobStatus
    content: list[int]


@dataclass(frozen=True)
class WorkProgressEvent(Event):
    """Native operation progress, separate from cleaning completion."""

    clean: int | None
    wash: int | None
    dry: int | None

    @property
    def cleaning_percentage(self) -> int | None:
        """Return cleaning progress in the native UI range."""
        return max(0, min(100, self.clean)) if type(self.clean) is int else None

    @property
    def washing_percentage(self) -> int | None:
        """Return washing progress in the native UI range."""
        return max(0, min(100, self.wash)) if type(self.wash) is int else None


@dataclass(frozen=True)
class RobotNotificationEvent(Event):
    """Native transient notification, distinct from an error or reminder."""

    code: int


@dataclass(frozen=True)
class ReminderEvent(Event):
    """Native reminder codes, distinct from error codes."""

    codes: tuple[int, ...]


@dataclass(frozen=True)
class TotalStatsEvent(Event):
    """Total stats event representation."""

    area: int
    time: int
    cleanings: int


@dataclass(frozen=True, kw_only=True)
class AvailabilityEvent(Event):
    """Availability event."""

    available: bool


@dataclass(frozen=True)
class OtaEvent(Event):
    """Ota event."""

    support_auto: bool
    auto_enabled: bool | None = None
    version: str | None = None
    status: str | None = None
    progress: int | None = None
    update_once: bool | None = None
    forced: bool | None = None
    result: int | str | None = None


@dataclass(frozen=True)
class StateEvent(Event):
    """State event representation."""

    state: State


@dataclass(frozen=True)
class VolumeEvent(Event):
    """Volume event."""

    volume: int
    maximum: int | None


@dataclass(frozen=True)
class EnableEvent(Event):
    """Enabled event."""

    enabled: bool


@dataclass(frozen=True)
class AutoAddCleanerEvent(EnableEvent):
    """Automatic detergent dispensing and native status."""

    state: int | None = None
    errors: tuple[int, ...] | None = None


@dataclass(frozen=True)
class SuperChargeEvent(EnableEvent):
    """Fast charging configuration."""

    level: int


@dataclass(frozen=True)
class MopExpandEvent(EnableEvent):
    """Mop extension configuration."""

    level: int


@dataclass(frozen=True)
class QuietHoursEvent(EnableEvent):
    """Native do-not-disturb interval."""

    start: str
    end: str


@dataclass(frozen=True)
class ChargeTimeEvent(EnableEvent):
    """Off-peak charging window."""

    start: str
    end: str


@dataclass(frozen=True)
class AICleanItemsEvent(Event):
    """AI item states indexed by native type."""

    items: dict[int, int]

    @property
    def particulate_cleaning(self) -> bool | None:
        """Return the reported particulate cleaning setting."""
        state = self.items.get(1)
        return bool(state) if type(state) is int and state in (0, 1) else None


@dataclass(frozen=True)
class FillLightEvent(Event):
    """Native work and video light configuration."""

    data: dict[str, Any]

    @property
    def work_light(self) -> bool | None:
        """Return the work illumination setting, not video illumination."""
        value = self.data.get("workMode")
        return bool(value) if type(value) is int and value in (0, 1) else None


@dataclass(frozen=True)
class SleepEvent(EnableEvent):
    """Robot sleep state."""


@dataclass(frozen=True)
class AdvancedModeEvent(EnableEvent):
    """Advanced mode event."""


@dataclass(frozen=True)
class ContinuousCleaningEvent(EnableEvent):
    """Continuous cleaning event."""


@dataclass(frozen=True)
class CarpetAutoFanBoostEvent(EnableEvent):
    """Carpet pressure event."""


@dataclass(frozen=True)
class CleanPreferenceEvent(EnableEvent):
    """CleanPreference event."""


@dataclass(frozen=True)
class MultimapStateEvent(EnableEvent):
    """Multimap state event."""


@dataclass(frozen=True)
class TrueDetectEvent(EnableEvent):
    """TrueDetect event."""

    level: int | None = None


@dataclass(frozen=True)
class VoiceAssistantStateEvent(EnableEvent):
    """VoiceAssistantState event."""

    life_remind: int | None = None
    wakeup_word: int | None = None


@dataclass(frozen=True)
class SweepModeEvent(EnableEvent):
    """SweepMode event ("Mop-Only" option)."""


@dataclass(frozen=True)
class ChildLockEvent(EnableEvent):
    """Child lock event."""


@dataclass(frozen=True)
class BorderSpinEvent(EnableEvent):
    """Border spin event."""


@dataclass(frozen=True)
class BorderSwitchEvent(EnableEvent):
    """Border switch event."""


@dataclass(frozen=True)
class CrossMapBorderWarningEvent(EnableEvent):
    """Cross map border warning event."""


@dataclass(frozen=True)
class MoveUpWarningEvent(EnableEvent):
    """Move up warning event."""


@dataclass(frozen=True)
class SafeProtectEvent(EnableEvent):
    """Safe protect event."""


@dataclass(frozen=True)
class CutDirectionEvent(Event):
    """Cut direction event representation."""

    angle: int


@dataclass(frozen=True)
class FirmwareEvent(Event):
    """Firmware event."""

    version: str
