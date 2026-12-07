"""Json commands module."""

from __future__ import annotations

from typing import TYPE_CHECKING

from . import auto_empty, station_action, station_state
from .advanced_mode import GetAdvancedMode, SetAdvancedMode
from .ai_clean_items import GetAICleanItems, SetAICleanItems
from .auto_add_cleaner import GetAutoAddCleaner, SetAutoAddCleaner
from .battery import GetBattery
from .beginner_guide import SetBeginnerOnlineGuide
from .block import GetBlock, SetBlock
from .border_spin import GetBorderSpin, SetBorderSpin
from .border_switch import GetBorderSwitch, SetBorderSwitch
from .carpet import GetCarpetAutoFanBoost, SetCarpetAutoFanBoost
from .charge import Charge
from .charge_state import GetChargeState
from .charge_time import GetChargeTime, SetChargeTime
from .child_lock import GetChildLock, SetChildLock
from .clean import Clean, CleanArea, CleanV2, GetCleanInfo, GetCleanInfoV2
from .clean_count import GetCleanCount, SetCleanCount
from .clean_logs import GetCleanLogs, GetCleanRecord
from .clean_preference import GetCleanPreference, SetCleanPreference
from .clean_task_queue import CleanTaskAction, GetCleanTaskQueue
from .clear_map import ClearMap
from .continuous_cleaning import (
    GetBreakPointStatus,
    GetContinuousCleaning,
    SetContinuousCleaning,
)
from .cross_map_border_warning import GetCrossMapBorderWarning, SetCrossMapBorderWarning
from .cut_direction import GetCutDirection, SetCutDirection
from .diagnostic import (
    DebugHeartbeat,
    GetDebugMsg,
    GetModuleDetail,
    SetFct,
    StartModuleCheck,
)
from .display import ClearDisplayStats, Display, GetDisplayStats
from .drying_duration import GetDryingDuration, SetDryingDuration
from .efficiency import (
    GetCustomAreaMode,
    GetEfficiencyMode,
    SetCustomAreaMode,
    SetEfficiencyMode,
)
from .error import CloseReminders, GetError, GetReminder
from .fan_speed import GetFanSpeed, SetFanSpeed
from .fill_light import GetFillLight, SetFillLight
from .life_span import GetLifeSpan, ResetLifeSpan
from .map import (
    GetCachedMapInfo,
    GetMajorMap,
    GetMapInfo,
    GetMapInfoV2,
    GetMapSet,
    GetMapSetV2,
    GetMapSubSet,
    GetMapTrace,
    GetMinorMap,
    MapInfoPing,
    SetMajorMap,
)
from .map.ai_map import GetAIMapV2
from .map.cached_map_info import SetCachedMapInfo
from .map.edit import SetMapOutline, SetMapSetV2
from .map.furniture import GetFurnitureInfoV2, SetFurnitureInfoV2
from .map.points import GetMapPoint, SetMapPoint
from .map.realtime_areas import GetRealtimeAreas
from .map.robot_state import GetRobotState
from .matter import GetChipAgentList, GetChipAgentNet, SetChipAgentList, SetChipAgentNet
from .mop_auto_wash_frequency import GetMopAutoWashFrequency, SetMopAutoWashFrequency
from .mop_expand import GetMopExpand, SetMopExpand
from .move import Move
from .moveup_warning import GetMoveUpWarning, SetMoveUpWarning
from .multimap_state import GetMultimapState, SetMultimapState
from .network import (
    GetDeviceInfo,
    GetNetInfo,
    GetNetInfoLegacy,
    GetWifiList,
    GetWifiScanList,
    SetWifiList,
)
from .ota import GetOta, SetOta, StartOta
from .play_sound import PlaySound
from .pos import GetMopPos, GetPos
from .quick_command import GetQuickCommand, SetQuickCommand
from .relocation import SetRelocationState
from .safe_protect import GetSafeProtect, SetSafeProtect
from .schedule import GetNextSchedule, GetSchedule, SetSchedule
from .sleep import GetSleep
from .stats import GetStats, GetTotalStats, GetWorkProgressReport
from .super_charge import GetSuperCharge, SetSuperCharge
from .sweep_mode import GetSweepMode, SetSweepMode
from .switch_state import GetSwitchState, SetSwitchState
from .time_zone import GetTimeZone, SetTimeZone
from .true_detect import GetTrueDetect, SetTrueDetect
from .video import GetAudioCallState, GetLiveLaunchPwdState, SetAudioCallState
from .voice import GetVoiceV2, SetVoiceV2
from .voice_assistant_state import GetVoiceAssistantState, SetVoiceAssistantState
from .volume import GetVolume, SetVolume
from .water_info import GetWaterInfo, SetWaterInfo
from .work_mode import GetWorkMode, SetWorkMode

if TYPE_CHECKING:
    from deebot_client.command import Command

    from .common import JsonCommand

__all__ = [
    "Charge",
    "Clean",
    "CleanArea",
    "CleanV2",
    "ClearMap",
    "GetAdvancedMode",
    "GetBattery",
    "GetBorderSpin",
    "GetBorderSwitch",
    "GetCachedMapInfo",
    "GetCarpetAutoFanBoost",
    "GetChargeState",
    "GetChildLock",
    "GetCleanCount",
    "GetCleanInfo",
    "GetCleanInfoV2",
    "GetCleanLogs",
    "GetCleanPreference",
    "GetContinuousCleaning",
    "GetCrossMapBorderWarning",
    "GetCutDirection",
    "GetEfficiencyMode",
    "GetError",
    "GetFanSpeed",
    "GetLifeSpan",
    "GetMajorMap",
    "GetMapInfoV2",
    "GetMapSet",
    "GetMapSetV2",
    "GetMapSubSet",
    "GetMapTrace",
    "GetMinorMap",
    "GetMopAutoWashFrequency",
    "GetMoveUpWarning",
    "GetMultimapState",
    "GetNetInfo",
    "GetNetInfoLegacy",
    "GetOta",
    "GetPos",
    "GetSafeProtect",
    "GetStats",
    "GetSweepMode",
    "GetTotalStats",
    "GetTrueDetect",
    "GetVoiceAssistantState",
    "GetVolume",
    "GetWaterInfo",
    "GetWorkMode",
    "PlaySound",
    "ResetLifeSpan",
    "SetAdvancedMode",
    "SetBorderSpin",
    "SetBorderSwitch",
    "SetCarpetAutoFanBoost",
    "SetChildLock",
    "SetCleanCount",
    "SetCleanPreference",
    "SetContinuousCleaning",
    "SetCrossMapBorderWarning",
    "SetCutDirection",
    "SetEfficiencyMode",
    "SetFanSpeed",
    "SetMajorMap",
    "SetMopAutoWashFrequency",
    "SetMoveUpWarning",
    "SetMultimapState",
    "SetOta",
    "SetRelocationState",
    "SetSafeProtect",
    "SetSweepMode",
    "SetTrueDetect",
    "SetVoiceAssistantState",
    "SetVolume",
    "SetWaterInfo",
    "SetWorkMode",
]

# fmt: off
# ordered by file asc
_COMMANDS: list[type[JsonCommand]] = [
    GetAdvancedMode,
    SetAdvancedMode,

    GetAICleanItems,
    SetAICleanItems,
    GetAutoAddCleaner,
    SetAutoAddCleaner,

    auto_empty.GetAutoEmpty,
    auto_empty.SetAutoEmpty,

    GetBorderSpin,
    SetBorderSpin,

    GetBorderSwitch,
    SetBorderSwitch,

    GetBattery,
    SetBeginnerOnlineGuide,
    GetBlock,
    SetBlock,

    GetCarpetAutoFanBoost,
    SetCarpetAutoFanBoost,

    GetCleanCount,
    SetCleanCount,

    GetCleanPreference,
    SetCleanPreference,

    ClearMap,

    Charge,

    GetChargeState,
    GetChargeTime,
    SetChargeTime,

    GetChildLock,
    SetChildLock,

    Clean,
    CleanV2,
    CleanArea,
    GetCleanInfo,
    GetCleanInfoV2,


    GetCleanLogs,
    GetCleanRecord,
    GetCleanTaskQueue,
    CleanTaskAction,

    GetBreakPointStatus,
    GetContinuousCleaning,
    SetContinuousCleaning,

    GetCrossMapBorderWarning,
    SetCrossMapBorderWarning,

    DebugHeartbeat,
    GetDebugMsg,
    GetModuleDetail,
    SetFct,
    StartModuleCheck,

    Display,
    GetDisplayStats,
    ClearDisplayStats,

    GetDryingDuration,
    SetDryingDuration,

    GetCustomAreaMode,
    SetCustomAreaMode,
    GetEfficiencyMode,
    SetEfficiencyMode,

    GetError,
    GetReminder,
    CloseReminders,

    GetFanSpeed,
    SetFanSpeed,

    GetFillLight,
    SetFillLight,
    GetLifeSpan,
    ResetLifeSpan,

    GetCachedMapInfo,
    GetMajorMap,
    GetMapInfo,
    GetMapInfoV2,
    MapInfoPing,
    GetMapSet,
    GetMapSetV2,
    GetMapSubSet,
    GetMapTrace,
    GetMinorMap,
    SetMajorMap,
    SetMapSetV2,
    SetCachedMapInfo,
    SetMapOutline,
    GetRealtimeAreas,
    GetFurnitureInfoV2,
    GetMapPoint,
    SetMapPoint,
    SetFurnitureInfoV2,

    GetMopAutoWashFrequency,
    SetMopAutoWashFrequency,

    GetChipAgentList,
    GetChipAgentNet,
    SetChipAgentList,
    SetChipAgentNet,
    GetMopExpand,
    SetMopExpand,
    GetMoveUpWarning,
    SetMoveUpWarning,

    GetMultimapState,
    SetMultimapState,

    GetNetInfo,
    GetNetInfoLegacy,
    GetDeviceInfo,
    GetWifiList,
    GetWifiScanList,
    SetWifiList,

    GetOta,
    SetOta,
    StartOta,

    PlaySound,

    GetPos,
    GetMopPos,
    GetRobotState,
    GetAIMapV2,

    GetQuickCommand,
    SetQuickCommand,
    SetRelocationState,

    GetSafeProtect,
    SetSafeProtect,

    GetSchedule,
    GetNextSchedule,
    SetSchedule,
    GetTimeZone,
    SetTimeZone,
    GetSleep,
    Move,
    GetAudioCallState,
    SetAudioCallState,
    GetLiveLaunchPwdState,
    station_action.StationAction,
    station_action.GetStationInfo,
    station_action.EmptyRobotWaterTank,

    station_state.GetStationState,

    GetSuperCharge,
    SetSuperCharge,
    GetSweepMode,
    SetSweepMode,

    GetSwitchState,
    SetSwitchState,

    GetStats,
    GetTotalStats,
    GetWorkProgressReport,

    GetTrueDetect,
    SetTrueDetect,

    GetVoiceV2,
    SetVoiceV2,

    GetVoiceAssistantState,
    SetVoiceAssistantState,

    GetVolume,
    SetVolume,

    GetWaterInfo,
    SetWaterInfo,

    GetWorkMode,
    SetWorkMode
]
# fmt: on

COMMANDS: dict[str, type[Command]] = {cmd.NAME: cmd for cmd in _COMMANDS}
