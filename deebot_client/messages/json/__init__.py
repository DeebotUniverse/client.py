"""Json messages."""

from __future__ import annotations

import re

from deebot_client.logging_filter import get_logger
from deebot_client.message import Message

from .auto_empty import OnAutoEmpty
from .battery import OnBattery
from .beginner_guide import OnBeginnerOnlineGuide
from .border_spin import OnBorderSpin
from .clean_task_queue import OnCleanTaskQueue
from .diagnostic import OnDebugMsg, OnModuleDetail
from .display import OnDisplayStats
from .gps_position import OnGpsPos
from .info import OnInfo
from .map import OnCachedMapInfo, OnMajorMap, OnMapInfo, OnMapInfoV2, OnMapSetV2
from .map.ai_map import OnAIMapV2
from .map.furniture import OnFurnitureInfoUpdate, OnFurnitureInfoV2
from .map.points import OnMapPoint
from .map.realtime_areas import OnRealtimeAreas
from .matter import OnChipAgentList, OnChipAgentNet
from .network import OnFWInfo, OnWifiScanList
from .ota import OnOta
from .quick_command import OnQuickCommand
from .robot_notification import OnEvt
from .schedule import OnNextSchedule, OnSchedule
from .station_state import OnStationState
from .stats import OnStats, ReportStats
from .voice import OnVoiceV2
from .work_state import OnWorkState

_LOGGER = get_logger(__name__)

__all__ = [
    "OnBattery",
    "OnCachedMapInfo",
    "OnGpsPos",
    "OnMajorMap",
    "OnMapInfoV2",
    "OnMapSetV2",
    "OnStats",
    "OnWorkState",
    "ReportStats",
]

# fmt: off
# ordered by file asc
_MESSAGES: list[type[Message]] = [
    OnAutoEmpty,

    OnBattery,
    OnBeginnerOnlineGuide,

    OnBorderSpin,

    OnCleanTaskQueue,
    OnDebugMsg,
    OnModuleDetail,
    OnDisplayStats,
    OnGpsPos,

    OnCachedMapInfo,
    OnMajorMap,
    OnMapInfo,
    OnMapInfoV2,
    OnMapSetV2,

    OnAIMapV2,
    OnFurnitureInfoV2,
    OnMapPoint,
    OnFurnitureInfoUpdate,
    OnRealtimeAreas,
    OnChipAgentList,
    OnChipAgentNet,
    OnInfo,
    OnFWInfo,
    OnWifiScanList,
    OnOta,
    OnQuickCommand,
    OnEvt,
    OnSchedule,
    OnNextSchedule,

    OnStationState,

    OnStats,
    ReportStats,

    OnVoiceV2,
    OnWorkState,
]
# fmt: on

MESSAGES: dict[str, type[Message]] = {message.NAME: message for message in _MESSAGES}

_MAP_LEGACY_COMMANDS = frozenset(
    {
        "getCachedMapInfo",
        "getMapSet",
        "getMapSubSet",
        "getMapTrace",
        "getMinorMap",
        "getMultiMapState",
    }
)

_LEGACY_USE_GET_COMMAND = _MAP_LEGACY_COMMANDS | frozenset(
    {
        "getAdvancedMode",
        "getBreakPoint",
        "getBreakPointStatus",
        "getRobotState",
        "getMopPos",
        "getCarpertPressure",
        "getCfState",
        "getBlock",
        "getTimeZone",
        "getAICleanItemState",
        "getFillLight",
        "getReCharge",
        "getMopExpandState",
        "getChargeTime",
        "getChargeState",
        "getStationInfo",
        "getCleanCount",
        "getCleanInfo",
        "getCleanPreference",
        "getEfficiency",
        "getCustomAreaMode",
        "getError",
        "getReminder",
        "getSleep",
        "getAudioCallState",
        "getLiveLaunchPwdState",
        "getWorkProgressReport",
        "getLifeSpan",
        "getNetInfo",
        "getWifiList",
        "getPos",
        "getSpeed",
        "getSweepMode",
        "getSwitchState",
        "getWashInfo",
        "getDryingDuration",
        "getChildLock",
        "getTotalStats",
        "getTrueDetect",
        "getVoiceAssistantState",
        "getVolume",
        "getWaterInfo",
        "getWorkMode",
    }
)


def get_legacy_message(
    message_name: str,
    converted_name: str,
    *,
    has_map: bool = True,
) -> type[Message] | None:
    """Try to find the message for the given name using legacy way."""
    # Handle message starting with "on","off","report" the same as "get" commands
    converted_name = re.sub(
        "^((on)|(off)|(report))",
        "get",
        converted_name,
    )

    if converted_name not in _LEGACY_USE_GET_COMMAND:
        _LOGGER.debug('Unknown message "%s"', message_name)
        return None

    if not has_map and converted_name in _MAP_LEGACY_COMMANDS:
        _LOGGER.debug(
            'Skipping legacy map fallback for "%s" on device without map capability',
            message_name,
        )
        return None

    from deebot_client.commands.json import (  # noqa: PLC0415
        COMMANDS,
    )

    if found_command := COMMANDS.get(converted_name, None):
        if issubclass(found_command, Message):
            _LOGGER.debug("Falling back to legacy way for %s", message_name)
            return found_command

        _LOGGER.debug('Command "%s" doesn\'t support message handling', converted_name)

    return None
