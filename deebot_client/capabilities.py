"""Device capabilities module."""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass, field, fields, is_dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, Protocol

from deebot_client.events import (
    AdvancedModeEvent,
    AICleanItemsEvent,
    AudioCallEvent,
    AutoAddCleanerEvent,
    AvailabilityEvent,
    BatteryEvent,
    BeginnerGuideEvent,
    BorderSpinEvent,
    BorderSwitchEvent,
    BreakPointStatusEvent,
    CachedMapInfoEvent,
    CarpetAutoFanBoostEvent,
    ChargeTimeEvent,
    ChildLockEvent,
    CleanCountEvent,
    CleanInfoEvent,
    CleanLogEvent,
    CleanPreferenceEvent,
    CleanRecordEvent,
    CleanTaskQueueEvent,
    ContinuousCleaningEvent,
    CrossMapBorderWarningEvent,
    CustomCommandEvent,
    CutDirectionEvent,
    ErrorCodesEvent,
    ErrorEvent,
    Event,
    FanSpeedEvent,
    FanSpeedLevel,
    FillLightEvent,
    JsonLifeSpan,
    LifeSpan,
    LifeSpanEvent,
    LiveLaunchPwdStateEvent,
    MajorMapEvent,
    MapChangedEvent,
    MapSetType,
    MapTraceEvent,
    MatterFabricEvent,
    MopExpandEvent,
    MoveUpWarningEvent,
    MultimapStateEvent,
    NetworkInfoEvent,
    NextScheduleEvent,
    OtaEvent,
    PositionsEvent,
    QuickCommandEvent,
    QuietHoursEvent,
    ReminderEvent,
    ReportStatsEvent,
    RoomsEvent,
    SafeProtectEvent,
    ScheduleEvent,
    SleepEvent,
    StateEvent,
    StationEvent,
    StatsEvent,
    SuperChargeEvent,
    SweepModeEvent,
    TimeZoneEvent,
    TotalStatsEvent,
    TrueDetectEvent,
    VoiceAssistantStateEvent,
    VoicePackageEvent,
    VolumeEvent,
    WorkMode,
    WorkModeEvent,
    WorkProgressEvent,
    auto_empty,
    mop_auto_wash_frequency,
    water_info,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from _typeshed import DataclassInstance

    from deebot_client.command import Command, CommandWithMessageHandling
    from deebot_client.commands import StationAction
    from deebot_client.commands.json.beginner_guide import BeginnerGuideStep
    from deebot_client.commands.json.display import DisplayParameters
    from deebot_client.commands.json.map.edit import StructuralFeature
    from deebot_client.commands.json.move import MoveDirection
    from deebot_client.commands.json.quick_command import QuickCommandDefinition
    from deebot_client.commands.json.schedule import ScheduleDefinition
    from deebot_client.commands.json.station_action import StationControl
    from deebot_client.events.auto_empty import AutoEmptyDetailsEvent
    from deebot_client.events.efficiency_mode import (
        CustomAreaMode,
        CustomAreaModeEvent,
        EfficiencyMode,
        EfficiencyModeEvent,
    )
    from deebot_client.events.map import (
        AIMapEvent,
        CachedMapDetailsEvent,
        MapFeatureType,
        MopPositionEvent,
        RobotMapStateEvent,
    )
    from deebot_client.events.network import (
        FirmwareDetailsEvent,
        WifiListEvent,
    )
    from deebot_client.events.quick_command import RoomCleaningParameters
    from deebot_client.events.station import (
        ChargeStateEvent,
        DryingDurationEvent,
        StationInfoEvent,
        WorkStateEvent,
    )
    from deebot_client.events.switch_state import SwitchStateEvent
    from deebot_client.models import CleanAction, CleanMode


def _get_events(
    capabilities: DataclassInstance | type[DataclassInstance],
) -> MappingProxyType[type[Event], list[Command]]:
    events = {}
    for field_ in fields(capabilities):
        if not field_.init:
            continue
        field_value = getattr(capabilities, field_.name)
        if isinstance(field_value, CapabilityEvent):
            events[field_value.event] = field_value.get
        elif is_dataclass(field_value):
            events.update(_get_events(field_value))

    return MappingProxyType(events)


@dataclass(frozen=True)
class CapabilityEvent[E: Event]:
    """Capability for an event with get command."""

    event: type[E]
    get: list[Command]


@dataclass(frozen=True)
class CapabilitySet[E: Event, **P](CapabilityEvent[E]):
    """Capability setCommand with event."""

    set: Callable[P, CommandWithMessageHandling]


@dataclass(frozen=True)
class CapabilitySetEnable[E: Event](CapabilitySet[E, [bool]]):
    """Capability for SetEnableCommand with event."""


@dataclass(frozen=True)
class CapabilityExecute[**P]:
    """Capability to execute a command."""

    execute: Callable[P, Command]


@dataclass(frozen=True, kw_only=True)
class CapabilityTypes[T]:
    """Capability to specify types support."""

    types: tuple[T, ...]


@dataclass(frozen=True, kw_only=True)
class CapabilityExecuteTypes[T](CapabilityTypes[T], CapabilityExecute[[T]]):
    """Capability to execute a command with types."""


@dataclass(frozen=True, kw_only=True)
class CapabilitySetTypes[E: Event, **P, T](CapabilitySet[E, P], CapabilityTypes[T]):
    """Capability for set command and types."""


@dataclass(frozen=True, kw_only=True)
class CapabilityNumber[E: Event, **P](CapabilitySet[E, P]):
    """Capability for a number entity with min and max."""

    min: int
    max: int


class AreaCleanCommand(Protocol):
    """Construct an area clean, optionally specifying its pass count."""

    def __call__(
        self, mode: CleanMode, area: list[int | float], cleanings: int = ..., /
    ) -> Command:
        """Construct a command with an explicit or native default count."""


@dataclass(frozen=True, kw_only=True)
class CapabilityCleanAction:
    """Capabilities for clean action."""

    command: Callable[[CleanAction], Command]
    area: AreaCleanCommand | None = None
    # When omitted, the robot uses its current global pass count.
    area_uses_global_count: bool = False


@dataclass(frozen=True, kw_only=True)
class CapabilityClean:
    """Capabilities for clean."""

    action: CapabilityCleanAction
    info: CapabilityEvent[CleanInfoEvent] | None = None
    breakpoint_status: CapabilityEvent[BreakPointStatusEvent] | None = None
    continuous: CapabilitySetEnable[ContinuousCleaningEvent] | None = None
    count: CapabilitySet[CleanCountEvent, [int]] | None = None
    log: CapabilityEvent[CleanLogEvent] | None = None
    local_records: CapabilityEvent[CleanRecordEvent] | None = None
    preference: CapabilitySetEnable[CleanPreferenceEvent] | None = None
    quick_commands: CapabilityEvent[QuickCommandEvent] | None = None
    save_quick_command: (
        CapabilityExecute[[str, QuickCommandDefinition, str, bool]] | None
    ) = None
    room_scenario: (
        Callable[[str, list[RoomCleaningParameters]], QuickCommandDefinition] | None
    ) = None
    delete_quick_command: CapabilityExecute[[str, str]] | None = None
    sort_quick_commands: CapabilityExecute[[str, list[str]]] | None = None
    start_quick_command: CapabilityExecute[[str]] | None = None
    task_queue: CapabilityEvent[CleanTaskQueueEvent] | None = None
    insert_tasks: CapabilityExecute[[int, int, list[dict[str, Any]]]] | None = None
    delete_task: CapabilityExecute[[int]] | None = None
    adjust_task: CapabilityExecute[[dict[str, Any], dict[str, int]]] | None = None
    schedules: CapabilityEvent[ScheduleEvent] | None = None
    next_schedule: CapabilityEvent[NextScheduleEvent] | None = None
    save_schedule: CapabilityExecute[[ScheduleDefinition, str | int | None]] | None = (
        None
    )
    enable_schedule: CapabilityExecute[[dict[str, Any], bool]] | None = None
    skip_schedule_once: CapabilityExecute[[dict[str, Any]]] | None = None
    delete_schedule: CapabilityExecute[[str | int]] | None = None
    work_mode: CapabilitySetTypes[WorkModeEvent, [WorkMode | str], WorkMode] | None = (
        None
    )


@dataclass(frozen=True)
class CapabilityCustomCommand[E: Event](CapabilityEvent[E]):
    """Capability custom command."""

    set: Callable[[str, Any], Command]


@dataclass(frozen=True, kw_only=True)
class CapabilityLifeSpan[T: LifeSpan | JsonLifeSpan = LifeSpan](
    CapabilityEvent[LifeSpanEvent], CapabilityTypes[T]
):
    """Capabilities for life span."""

    reset: Callable[[T], Command]


@dataclass(frozen=True, kw_only=True)
class CapabilityMap:
    """Capabilities for map."""

    cached_info: CapabilityEvent[CachedMapInfoEvent]
    changed: CapabilityEvent[MapChangedEvent]
    clear: CapabilityExecute[[]] | None = None
    info: CapabilityExecute[[str]] | None = None
    grid: CapabilityExecute[[str]] | None = None
    wifi_signal_grid: CapabilityExecute[[str]] | None = None
    grid_ping: CapabilityExecute[[]] | None = None
    major: (
        CapabilityEvent[MajorMapEvent] | CapabilitySet[MajorMapEvent, [str]] | None
    ) = None
    minor: CapabilityExecute[[int, str]] | None = None
    multi_state: CapabilitySetEnable[MultimapStateEvent] | None = None
    disable_multi_state: CapabilityExecute[[str]] | None = None
    position: CapabilityEvent[PositionsEvent]
    robot_state: CapabilityEvent[RobotMapStateEvent] | None = None
    mop_position: CapabilityEvent[MopPositionEvent] | None = None
    ai_map: CapabilityEvent[AIMapEvent] | None = None
    relocation: CapabilityExecute[[]] | None = None
    rooms: CapabilityEvent[RoomsEvent]
    set: CapabilityExecute[[str, MapSetType]]
    trace: CapabilityEvent[MapTraceEvent]
    rename_room: CapabilityExecute[[str, int, str, str | int]] | None = None
    merge_rooms: CapabilityExecute[[str, list[int]]] | None = None
    divide_room: CapabilityExecute[[str, int, tuple[int, int, int, int]]] | None = None
    set_restricted_zone: (
        CapabilityExecute[[str, MapSetType, list[int], str, int | None]] | None
    ) = None
    delete_restricted_zone: CapabilityExecute[[str, MapSetType, int]] | None = None
    features: CapabilityExecute[[str, MapFeatureType]] | None = None
    cached_details: CapabilityEvent[CachedMapDetailsEvent] | None = None
    rename: CapabilityExecute[[str, str]] | None = None
    rotate: CapabilityExecute[[str, int]] | None = None
    select: CapabilityExecute[[str]] | None = None
    backup: CapabilityExecute[[str]] | None = None
    restore: CapabilityExecute[[str, str]] | None = None
    replace: CapabilityExecute[[str, str, str]] | None = None
    resolve_expansion: CapabilityExecute[[str, str, bool]] | None = None
    save: CapabilityExecute[[str, dict[str, int] | None]] | None = None
    delete: CapabilityExecute[[str]] | None = None
    set_structural_feature: (
        CapabilityExecute[[str, MapFeatureType, StructuralFeature, int | None]] | None
    ) = None
    delete_structural_feature: CapabilityExecute[[str, MapFeatureType, int]] | None = (
        None
    )
    set_outline: CapabilityExecute[[str, list[str]]] | None = None
    remove_room: CapabilityExecute[[str, int, int]] | None = None
    quick_building: CapabilityExecute[[]] | None = None
    rebuild: CapabilityExecute[[str]] | None = None
    clear_building_map: CapabilityExecute[[str]] | None = None
    realtime_areas: CapabilityExecute[[str]] | None = None
    patrol_points: CapabilityExecute[[str]] | None = None
    add_patrol_points: CapabilityExecute[[str, list[tuple[int, int]]]] | None = None
    modify_patrol_points: (
        CapabilityExecute[[str, list[tuple[int | str, int, int]]]] | None
    ) = None
    delete_patrol_points: CapabilityExecute[[str, list[int | str]]] | None = None
    go_to_point: CapabilityExecute[[int, int]] | None = None
    room_sequence: CapabilityExecute[[str, dict[int, int]]] | None = None
    room_material: CapabilityExecute[[str, int, str]] | None = None
    pet_areas: (
        CapabilityExecute[
            [
                str,
                dict[int, bool],
                list[tuple[int | None, tuple[int, int, int, int]]],
                list[int],
            ]
        ]
        | None
    ) = None
    set_carpet: CapabilityExecute[[str, list[int], str, str, int | None]] | None = None
    add_full_carpet: (
        CapabilityExecute[[str, str | int, str, list[int], int | None]] | None
    ) = None
    set_full_carpet: CapabilityExecute[[str, str | int, str, str, list[int]]] | None = (
        None
    )
    delete_carpet: CapabilityExecute[[str, str | int, bool]] | None = None
    furniture: CapabilityExecute[[str]] | None = None
    set_furniture: CapabilityExecute[[str, str | int, str, str, bool]] | None = None
    delete_furniture: CapabilityExecute[[str, str | int]] | None = None


@dataclass(frozen=True, kw_only=True)
class CapabilityStats:
    """Capabilities for statistics."""

    clean: CapabilityEvent[StatsEvent]
    report: CapabilityEvent[ReportStatsEvent]
    total: CapabilityEvent[TotalStatsEvent]
    progress: CapabilityEvent[WorkProgressEvent] | None = None


@dataclass(frozen=True, kw_only=True)
class CapabilitySwitchSettings:
    """Named settings backed by the common native switch-state event."""

    state: CapabilityEvent[SwitchStateEvent]
    carpet_strategy: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    carpet_first: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    carpet_fine: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    carpet_tassel: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    floor_direction: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    auto_mop: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    stain_detection: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    pet_presence: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    pet_obstruction: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    entrust_clean: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    agent_clean: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    dust_box_drying: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    detergent_concentration: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = (
        None
    )
    yiko_speak_mode: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    yiko_robo_gpt: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = None
    ultrasonic_recognition: CapabilitySetTypes[SwitchStateEvent, [int], int] | None = (
        None
    )


@dataclass(frozen=True, kw_only=True)
class CapabilityWashSettings:
    """Composite wash settings backed by a common native wash-info event."""

    state: CapabilityEvent[mop_auto_wash_frequency.WashInfoEvent]
    mode: (
        CapabilitySetTypes[mop_auto_wash_frequency.WashInfoEvent, [int], int] | None
    ) = None
    frequency_mode: (
        CapabilitySetTypes[mop_auto_wash_frequency.WashInfoEvent, [int], int] | None
    ) = None
    dry_mop: (
        CapabilitySetTypes[mop_auto_wash_frequency.WashInfoEvent, [int], int] | None
    ) = None


@dataclass(frozen=True, kw_only=True)
class CapabilitySettings:
    """Capabilities for settings."""

    advanced_mode: CapabilitySetEnable[AdvancedModeEvent] | None = None
    custom_area_mode: (
        CapabilitySetTypes[CustomAreaModeEvent, [CustomAreaMode], CustomAreaMode] | None
    ) = None
    voice_life_reminder: CapabilityExecute[[bool]] | None = None
    voice_wakeup_word: CapabilityExecute[[VoiceAssistantStateEvent, int]] | None = None
    voice_package: CapabilitySet[VoicePackageEvent, [bool, str, str]] | None = None
    ir_remote_demo: CapabilityExecute[[]] | None = None
    display_demo: CapabilityExecute[[DisplayParameters]] | None = None
    display_stats: CapabilityExecute[[]] | None = None
    clear_display_stats: CapabilityExecute[[]] | None = None
    beginner_guide: CapabilityEvent[BeginnerGuideEvent] | None = None
    set_beginner_guide: CapabilityExecute[[BeginnerGuideStep]] | None = None
    quiet_hours: CapabilitySet[QuietHoursEvent, [bool, str, str]] | None = None
    time_zone: CapabilitySet[TimeZoneEvent, [str]] | None = None
    carpet_auto_fan_boost: CapabilitySetEnable[CarpetAutoFanBoostEvent] | None = None
    efficiency_mode: (
        CapabilitySetTypes[EfficiencyModeEvent, [EfficiencyMode | str], EfficiencyMode]
        | None
    ) = None
    border_spin: CapabilitySetEnable[BorderSpinEvent] | None = None
    border_switch: CapabilitySetEnable[BorderSwitchEvent] | None = None
    child_lock: CapabilitySetEnable[ChildLockEvent] | None = None
    cut_direction: CapabilitySet[CutDirectionEvent, [int]] | None = None
    mop_auto_wash_frequency: (
        CapabilityNumber[mop_auto_wash_frequency.MopAutoWashFrequencyEvent, [int]]
        | CapabilitySetTypes[
            mop_auto_wash_frequency.MopAutoWashFrequencyEvent, [int], int
        ]
        | None
    ) = None
    moveup_warning: CapabilitySetEnable[MoveUpWarningEvent] | None = None
    cross_map_border_warning: CapabilitySetEnable[CrossMapBorderWarningEvent] | None = (
        None
    )
    safe_protect: CapabilitySetEnable[SafeProtectEvent] | None = None
    ota: CapabilitySetEnable[OtaEvent] | CapabilityEvent[OtaEvent] | None = None
    ota_once: CapabilityExecute[[]] | None = None
    ota_start: CapabilityExecute[[]] | None = None
    sweep_mode: CapabilitySetEnable[SweepModeEvent] | None = None
    true_detect: CapabilitySetEnable[TrueDetectEvent] | None = None
    voice_assistant: CapabilitySetEnable[VoiceAssistantStateEvent] | None = None
    volume: CapabilitySet[VolumeEvent, [int]] | None = None
    mop_expand: (
        CapabilitySet[MopExpandEvent, [bool, int | None]]
        | CapabilitySetTypes[MopExpandEvent, [bool, int | None], int]
        | None
    ) = None
    mop_expand_forced: bool = False
    particulate_cleaning: CapabilitySet[AICleanItemsEvent, [bool, bool]] | None = None
    work_light: CapabilitySet[FillLightEvent, [bool]] | None = None
    switch_state: CapabilitySwitchSettings | None = None


@dataclass(frozen=True, kw_only=True)
class CapabilityStation:
    """Capabilities for the station."""

    action: CapabilityExecuteTypes[StationAction]
    auto_empty: CapabilitySetTypes[
        auto_empty.AutoEmptyEvent,
        [bool | None, auto_empty.Frequency | str | None],
        auto_empty.Frequency,
    ]
    state: CapabilityEvent[StationEvent]
    auto_empty_details: (
        CapabilityEvent[AutoEmptyDetailsEvent]
        | CapabilitySetTypes[AutoEmptyDetailsEvent, [int], int]
        | None
    ) = None
    work_state: CapabilityEvent[WorkStateEvent] | None = None
    control: CapabilityExecute[[StationAction, StationControl]] | None = None
    maintenance: CapabilityExecuteTypes[StationAction] | None = None
    info: CapabilityEvent[StationInfoEvent] | None = None
    charge_state: CapabilityEvent[ChargeStateEvent] | None = None
    empty_robot_water_tank: CapabilityExecute[[]] | None = None
    wash_info: CapabilityWashSettings | None = None
    drying_duration: CapabilitySetTypes[DryingDurationEvent, [int], int] | None = None
    auto_add_cleaner: CapabilitySetEnable[AutoAddCleanerEvent] | None = None
    super_charge: (
        CapabilitySet[SuperChargeEvent, [bool, int | None]]
        | CapabilitySetTypes[SuperChargeEvent, [bool, int | None], int]
        | None
    ) = None
    super_charge_forced: bool = False
    charge_time: (
        CapabilitySet[ChargeTimeEvent, [bool, str | None, str | None]] | None
    ) = None


@dataclass(frozen=True, kw_only=True)
class CapabilityWater:
    """Capabilities for water."""

    amount: (
        CapabilitySetTypes[
            water_info.WaterAmountEvent,
            [water_info.WaterAmount | str],
            water_info.WaterAmount,
        ]
        | CapabilityNumber[water_info.WaterCustomAmountEvent, [int]]
    )
    mop_attached: CapabilityEvent[water_info.MopAttachedEvent]


@dataclass(frozen=True, kw_only=True)
class CapabilityDiagnostic:
    """Explicit operations for an authorized service session.

    Session authorization, entry, heartbeat lifecycle and exit remain the
    caller's responsibility. These commands are not periodic refreshes.
    """

    module_detail: CapabilityExecute[[str]] | None = None
    debug_message: CapabilityExecute[[]] | None = None
    service_mode: CapabilityExecute[[bool]] | None = None
    diagnostic_heartbeat: CapabilityExecute[[str]] | None = None
    module_check: CapabilityExecute[[str, str]] | None = None


@dataclass(frozen=True, kw_only=True)
class Capabilities(ABC):
    """Capabilities."""

    device_type: DeviceType = field(kw_only=False)

    availability: CapabilityEvent[AvailabilityEvent]
    battery: CapabilityEvent[BatteryEvent]
    charge: CapabilityExecute[[]]
    clean: CapabilityClean
    custom: CapabilityCustomCommand[CustomCommandEvent]
    error: CapabilityEvent[ErrorEvent]
    error_codes: CapabilityEvent[ErrorCodesEvent] | None = None
    reminder: CapabilityEvent[ReminderEvent] | None = None
    close_reminders: CapabilityExecute[[list[int]]] | None = None
    diagnostic: CapabilityDiagnostic | None = None
    sleep: CapabilityEvent[SleepEvent] | None = None
    move: CapabilityExecute[[MoveDirection]] | None = None
    audio_call: CapabilitySet[AudioCallEvent, [bool, str]] | None = None
    video_access: CapabilityEvent[LiveLaunchPwdStateEvent] | None = None
    fan_speed: (
        CapabilitySetTypes[FanSpeedEvent, [FanSpeedLevel | str], FanSpeedLevel] | None
    ) = None
    life_span: CapabilityLifeSpan | CapabilityLifeSpan[LifeSpan | JsonLifeSpan]
    map: CapabilityMap | None = None
    network: CapabilityEvent[NetworkInfoEvent]
    firmware_details: CapabilityEvent[FirmwareDetailsEvent] | None = None
    saved_wifi: CapabilityEvent[WifiListEvent] | None = None
    wifi_scan: CapabilityExecute[[]] | None = None
    add_wifi: CapabilityExecute[[str, str]] | None = None
    delete_wifi: CapabilityExecute[[str]] | None = None
    matter_fabrics: CapabilityEvent[MatterFabricEvent] | None = None
    remove_matter_fabric: CapabilityExecute[[str | int]] | None = None
    clear_matter_fabrics: CapabilityExecute[[]] | None = None
    matter_pairing_status: CapabilityExecute[[]] | None = None
    matter_pairing: CapabilityExecute[[bool]] | None = None
    play_sound: CapabilityExecute[[]]
    settings: CapabilitySettings
    state: CapabilityEvent[StateEvent]
    station: CapabilityStation | None = None
    stats: CapabilityStats
    water: CapabilityWater | None = None

    _events: MappingProxyType[type[Event], list[Command]] = field(init=False)

    def __post_init__(self) -> None:
        """Post init."""
        object.__setattr__(self, "_events", _get_events(self))

    def get_refresh_commands(self, event: type[Event]) -> list[Command]:
        """Return refresh command for given event."""
        return self._events.get(event, [])


class DeviceType(StrEnum):
    """Device type."""

    VACUUM = "vacuum"
    MOWER = "mower"
