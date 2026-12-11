"""Tests for the DEEBOT T90S PRO OMNI (298z64) profile.

Expected payloads follow the installed shakespearesh5 module. Open
deviations remain strict xfails until their contracts are implemented.
"""

from __future__ import annotations

import importlib
from typing import TYPE_CHECKING, Any
from unittest.mock import AsyncMock, Mock

import pytest

from deebot_client.authentication import Authenticator
from deebot_client.capabilities import Capabilities, CapabilitySetTypes
from deebot_client.commands import StationAction
from deebot_client.commands.json.ai_clean_items import (
    GetAICleanItems,
    SetAICleanItems,
    SetParticulateCleaning,
)
from deebot_client.commands.json.auto_add_cleaner import (
    GetAutoAddCleaner,
    SetAutoAddCleaner,
)
from deebot_client.commands.json.auto_empty import (
    SetAutoEmptyWithIntensity,
)
from deebot_client.commands.json.beginner_guide import SetBeginnerOnlineGuide
from deebot_client.commands.json.block import GetBlock, SetBlock
from deebot_client.commands.json.charge_time import GetChargeTime, SetChargeTime
from deebot_client.commands.json.clean import (
    CleanAreaFreeV2,
    CleanV2ActOnly,
    GetCleanInfoV2,
)
from deebot_client.commands.json.clean_logs import GetCleanRecord
from deebot_client.commands.json.clean_task_queue import (
    AdjustCleanTask,
    DeleteCleanTask,
    GetCleanTaskQueue,
    InsertCleanTasks,
)
from deebot_client.commands.json.clear_map import ClearBuildingMap
from deebot_client.commands.json.continuous_cleaning import GetBreakPointStatus
from deebot_client.commands.json.diagnostic import (
    DebugHeartbeat,
    GetDebugMsg,
    GetModuleDetail,
    SetFct,
    StartModuleCheck,
)
from deebot_client.commands.json.display import (
    ClearDisplayStats,
    Display,
    GetDisplayStats,
    StartIRRemoteDemo,
)
from deebot_client.commands.json.drying_duration import SetDryingDuration
from deebot_client.commands.json.efficiency import GetCustomAreaMode, SetCustomAreaMode
from deebot_client.commands.json.error import CloseReminders, GetReminder
from deebot_client.commands.json.fill_light import (
    GetFillLight,
    SetFillLight,
    SetWorkLight,
)
from deebot_client.commands.json.life_span import GetLifeSpan, ResetJsonLifeSpan
from deebot_client.commands.json.map import (
    GetCachedMapInfo,
    GetMapInfo,
    GetMapInfoV2,
    GetMapSetV2Paged,
    GetMapTraceLargePage,
    MapInfoPing,
)
from deebot_client.commands.json.map.ai_map import GetAIMapV2
from deebot_client.commands.json.map.cached_map_info import (
    BackupMap,
    DeleteMap,
    RenameMap,
    ReplaceMap,
    ResolveMapExpansion,
    RestoreMap,
    RotateMap,
    SaveMap,
    SelectMap,
)
from deebot_client.commands.json.map.edit import (
    AddFullCarpet,
    DeleteCarpet,
    DeleteRestrictedZone,
    DeleteStructuralFeature,
    DivideRoom,
    MergeRooms,
    RemoveRoom,
    RenameRoom,
    SetCarpet,
    SetFullCarpet,
    SetMapOutline,
    SetPetAreas,
    SetRestrictedZone,
    SetRoomMaterial,
    SetRoomSequence,
    SetStructuralFeature,
)
from deebot_client.commands.json.map.furniture import (
    DeleteFurniture,
    GetFurnitureInfoV2,
    SetFurniture,
)
from deebot_client.commands.json.map.points import (
    AddMapPoints,
    DeleteMapPoints,
    GetMapPoint,
    GoToMapPoint,
    ModifyMapPoints,
)
from deebot_client.commands.json.map.realtime_areas import GetRealtimeAreas
from deebot_client.commands.json.map.robot_state import GetRobotState
from deebot_client.commands.json.matter import (
    ClearMatterFabrics,
    GetChipAgentList,
    GetChipAgentNet,
    RemoveMatterFabric,
    SetChipAgentNet,
)
from deebot_client.commands.json.mop_auto_wash_frequency import (
    GetMopAutoWashFrequency,
    SetNativeWashInfo,
    WashSetting,
)
from deebot_client.commands.json.mop_expand import GetMopExpand, SetMopExpand
from deebot_client.commands.json.move import Move
from deebot_client.commands.json.network import (
    AddWifiNetwork,
    DeleteWifiNetwork,
    GetDeviceInfo,
    GetWifiList,
    GetWifiScanList,
)
from deebot_client.commands.json.ota import GetOta, ScheduleOtaOnce, StartOta
from deebot_client.commands.json.pos import GetMopPos, GetPosV2
from deebot_client.commands.json.quick_command import (
    CleanQuickCommand,
    DeleteQuickCommand,
    GetQuickCommand,
    SaveQuickCommand,
    SortQuickCommands,
)
from deebot_client.commands.json.schedule import (
    DeleteSchedule,
    GetNextSchedule,
    GetSchedule,
    SaveSchedule,
    SetScheduleEnabled,
)
from deebot_client.commands.json.sleep import GetSleep
from deebot_client.commands.json.station_action import StationControl
from deebot_client.commands.json.station_state import GetStationState
from deebot_client.commands.json.stats import GetWorkProgressReport
from deebot_client.commands.json.super_charge import GetSuperCharge, SetSuperCharge
from deebot_client.commands.json.switch_state import (
    GetSwitchState,
    SetDetergentConcentration,
    SetSwitchState,
    SwitchFunction,
)
from deebot_client.commands.json.time_zone import GetTimeZone, SetTimeZone
from deebot_client.commands.json.true_detect import SetTrueDetect
from deebot_client.commands.json.video import (
    GetAudioCallState,
    GetLiveLaunchPwdState,
    SetAudioCallState,
)
from deebot_client.commands.json.voice import GetVoiceV2, SetVoiceV2
from deebot_client.commands.json.voice_assistant_state import (
    GetVoiceAssistantState,
    SetVoiceLifeReminder,
    SetVoiceWakeupWord,
)
from deebot_client.commands.json.volume import SetVolume
from deebot_client.commands.json.work_state import GetWorkState
from deebot_client.event_bus import EventBus
from deebot_client.events import (
    AICleanItemsEvent,
    AudioCallEvent,
    AutoAddCleanerEvent,
    BeginnerGuideEvent,
    BreakPointStatusEvent,
    CarpetAutoFanBoostEvent,
    ChargeTimeEvent,
    CleanInfoEvent,
    CleanRecordEvent,
    CleanTaskQueueEvent,
    ContinuousCleaningEvent,
    DebugMessageEvent,
    DisplayStatsEvent,
    ErrorCodesEvent,
    Event,
    FillLightEvent,
    JsonLifeSpan,
    LifeSpan,
    LiveLaunchPwdStateEvent,
    MapSetType,
    MapTraceEvent,
    MatterFabricEvent,
    MatterPairingEvent,
    ModuleDetailEvent,
    MopExpandEvent,
    NextScheduleEvent,
    OtaEvent,
    QuickCommandEvent,
    QuietHoursEvent,
    ReminderEvent,
    ReportStatsEvent,
    RobotNotificationEvent,
    ScheduleEvent,
    SleepEvent,
    StateEvent,
    SuperChargeEvent,
    TimeZoneEvent,
    TrueDetectEvent,
    VoiceAssistantStateEvent,
    VoicePackageEvent,
    VolumeEvent,
    WorkProgressEvent,
)
from deebot_client.events.auto_empty import (
    AutoEmptyDetailsEvent,
    AutoEmptyEvent,
    Frequency,
)
from deebot_client.events.efficiency_mode import CustomAreaMode, CustomAreaModeEvent
from deebot_client.events.map import (
    AIMapEvent,
    CachedMapDetailsEvent,
    FurnitureEvent,
    MapFeatureType,
    MapGridEvent,
    MapPointEvent,
    MopPositionEvent,
    RealtimeAreasEvent,
    RobotMapStateEvent,
)
from deebot_client.events.mop_auto_wash_frequency import (
    MopAutoWashFrequencyEvent,
    WashInfoEvent,
)
from deebot_client.events.network import WifiScanEvent
from deebot_client.events.station import (
    DryingDurationEvent,
    State as StationState,
    StationEvent,
    WorkStateEvent,
)
from deebot_client.events.switch_state import SwitchStateEvent
from deebot_client.message import HandlingState
from deebot_client.messages import get_message
from deebot_client.models import (
    ApiDeviceInfo,
    CleanAction,
    CleanMode,
    Credentials,
    State,
)
from tests.helpers import get_request_json, get_success_body

if TYPE_CHECKING:
    from deebot_client.command import Command
    from deebot_client.models import StaticDeviceInfo


def _device_info() -> StaticDeviceInfo:
    module = importlib.import_module("deebot_client.hardware.298z64")
    info: StaticDeviceInfo = module.get_device_info()
    return info


async def _assert_native_notification(name: str, data: Any, event: Event) -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message(name, info)
    assert decoder is not None
    assert decoder.handle(bus, {"body": {"data": data}}).state == HandlingState.SUCCESS
    assert bus.get_last_event(type(event)) == event
    await bus.teardown()


def test_298z64_wiring() -> None:
    caps = _device_info().capabilities
    assert type(caps) is Capabilities
    assert caps.clean.action.command is CleanV2ActOnly
    assert caps.clean.action.area is CleanAreaFreeV2
    assert caps.map is not None
    assert caps.map.info is not None
    assert caps.map.info.execute is GetMapInfoV2
    assert caps.map.set.execute is GetMapSetV2Paged
    assert caps.map.trace.get == [GetMapTraceLargePage()]
    assert caps.map.position.get == [GetPosV2()]
    assert caps.station is not None
    assert caps.station.state.get == [GetWorkState()]
    assert caps.station.state.get != [GetStationState()]
    assert caps.life_span is not None
    assert len(caps.life_span.types) == 12
    assert JsonLifeSpan.BRUSH_COVER in caps.life_span.types
    assert JsonLifeSpan.REPLACEABLE_MOP_WASHING_TRAY in caps.life_span.types


def test_forced_setting_levels() -> None:
    """Expose the native H5 level choices without losing the underlying commands."""
    caps = _device_info().capabilities
    assert caps.settings.mop_expand_forced
    expand = caps.settings.mop_expand
    assert isinstance(expand, CapabilitySetTypes)
    assert expand.types == (0, 1)
    assert expand.set(True, 1) == SetMopExpand(True, 1)
    assert expand.set(False, None) == SetMopExpand(False)
    assert caps.station is not None
    assert caps.station.super_charge_forced
    charge = caps.station.super_charge
    assert isinstance(charge, CapabilitySetTypes)
    assert charge.types == (0, 1)
    assert charge.set(True, 1) == SetSuperCharge(True, 1)
    assert charge.set(False, None) == SetSuperCharge(False)


@pytest.mark.parametrize(
    ("command", "args"),
    [
        (
            CleanV2ActOnly(CleanAction.START),
            {"act": "start", "content": {"type": "auto"}},
        ),
        (CleanV2ActOnly(CleanAction.PAUSE), {"act": "pause"}),
        (CleanV2ActOnly(CleanAction.RESUME), {"act": "resume"}),
        (CleanV2ActOnly(CleanAction.STOP), {"act": "stop"}),
        (
            CleanAreaFreeV2(CleanMode.SPOT_AREA, [9, 10]),
            {"act": "start", "content": {"type": "freeClean", "value": "1,9;1,10"}},
        ),
        (
            CleanAreaFreeV2(CleanMode.CUSTOM_AREA, [-1500.0, 200, 1500, 3200]),
            {
                "act": "start",
                "content": {"type": "freeClean", "value": "3,null,1500,3200,-1500,200"},
            },
        ),
        (GetMapSetV2Paged("1"), {"mid": "1", "type": "ar", "count": 15, "start": 0}),
        (
            GetMapSetV2Paged("1", MapSetType.VIRTUAL_WALLS),
            {"mid": "1", "type": "vw", "count": 15, "start": 0},
        ),
        (GetMapTraceLargePage(), {"pointCount": 4000, "traceStart": 0}),
    ],
)
def test_298z64_payload_matches_h5(command: Command, args: Any) -> None:
    assert command._args == args


def test_map_trace_large_page_requests_next_page() -> None:
    data, _ = get_request_json(
        get_success_body(
            {
                "tid": "1",
                "totalCount": 5000,
                "traceStart": 0,
                "pointCount": 4000,
                "traceValue": "REMOVED",
            }
        )
    )
    bus = Mock(spec_set=EventBus)
    result = GetMapTraceLargePage()._handle_response(bus, data)
    assert result.state == HandlingState.SUCCESS
    bus.notify.assert_any_call(MapTraceEvent(start=0, total=5000, data="REMOVED"))
    assert result.requested_commands == [GetMapTraceLargePage(4000)]
    assert type(result.requested_commands[0]) is GetMapTraceLargePage


async def _execute_profile_command(
    command: Command, responses: list[dict[str, Any]], *, wrapped: bool = True
) -> tuple[list[dict[str, Any]], EventBus]:
    bus = EventBus(AsyncMock(), _device_info().capabilities)
    auth = Mock(spec_set=Authenticator)
    auth.authenticate = AsyncMock(return_value=Credentials("token", "user", 9999))
    raw = [get_request_json(get_success_body(data))[0] for data in responses]
    if not wrapped:
        raw = [{"ret": response["ret"], **response["resp"]} for response in raw]
    auth.post_authenticated = AsyncMock(side_effect=raw)
    device = ApiDeviceInfo(
        {
            "company": "company",
            "did": "did",
            "name": "name",
            "nick": "nick",
            "resource": "resource",
            "class": "298z64",
        }
    )
    await command.execute(auth, device, bus)
    return [call.args[1] for call in auth.post_authenticated.call_args_list], bus


@pytest.mark.parametrize(
    ("enabled", "frequency", "initial", "expected"),
    [
        (
            None,
            "auto",
            {"enable": 0, "frequency": "manual", "intensity": 1, "status": 0},
            {"enable": 1, "frequency": "auto", "intensity": 1},
        ),
        (
            True,
            None,
            {"enable": 0, "frequency": "manual", "intensity": 1, "status": 0},
            {"enable": 1, "frequency": "manual", "intensity": 1},
        ),
        (
            False,
            None,
            {"enable": 1, "frequency": "smart", "intensity": 0},
            {"enable": 0, "frequency": "smart", "intensity": 0},
        ),
        (
            True,
            None,
            {"enable": 0, "frequency": "auto", "intensity": 1},
            {"enable": 1, "frequency": "auto", "intensity": 1},
        ),
        (
            None,
            "smart",
            {"enable": 0, "frequency": "auto", "intensity": 0},
            {"enable": 1, "frequency": "smart", "intensity": 0},
        ),
        (
            None,
            "auto",
            {"enable": 1, "frequency": "smart", "intensity": 1},
            {"enable": 1, "frequency": "auto", "intensity": 1},
        ),
    ],
)
async def test_auto_empty_composite_payload(
    enabled: bool | None,
    frequency: str | None,
    initial: dict[str, Any],
    expected: dict[str, Any],
) -> None:
    station = _device_info().capabilities.station
    assert station is not None
    assert station.auto_empty.set is SetAutoEmptyWithIntensity
    calls, bus = await _execute_profile_command(
        station.auto_empty.set(enabled, frequency), [initial, {}, expected]
    )
    assert [call["cmdName"] for call in calls] == [
        "getAutoEmpty",
        "setAutoEmpty",
        "getAutoEmpty",
    ]
    assert calls[1]["payload"]["body"]["data"] == expected
    assert bus.get_last_event(AutoEmptyDetailsEvent) == AutoEmptyDetailsEvent(
        bool(expected["enable"]), expected["frequency"], expected["intensity"]
    )
    assert bus.get_last_event(AutoEmptyEvent) == AutoEmptyEvent(
        bool(expected["enable"]),
        Frequency(expected["frequency"]) if expected["frequency"] != "manual" else None,
    )
    await bus.teardown()


@pytest.mark.parametrize("intensity", [None, True, 2])
async def test_auto_empty_incomplete_read(intensity: object) -> None:
    calls, bus = await _execute_profile_command(
        SetAutoEmptyWithIntensity(False),
        [{"enable": 1, "frequency": "auto", "intensity": intensity}],
    )
    assert [call["cmdName"] for call in calls] == ["getAutoEmpty"]
    await bus.teardown()


def test_auto_empty_p2p_refresh() -> None:
    command = SetAutoEmptyWithIntensity.create_from_mqtt(
        b'{"body":{"data":{"enable":1,"frequency":"smart","intensity":0}}}'
    )
    bus = Mock(spec_set=EventBus)
    bus.capabilities = _device_info().capabilities
    command.handle_mqtt_p2p(bus, b'{"body":{"code":0,"msg":"ok"}}')
    bus.request_refresh.assert_called_once_with(AutoEmptyDetailsEvent)


@pytest.mark.parametrize(
    ("command_type", "payload", "event"),
    [
        (SetVolume, b'{"body":{"data":{"volume":6,"total":10}}}', VolumeEvent(6, 10)),
        (
            SetTrueDetect,
            b'{"body":{"data":{"enable":1,"level":0}}}',
            TrueDetectEvent(True, 0),
        ),
    ],
)
def test_composite_mqtt_fields_preserved(
    command_type: type[SetVolume | SetTrueDetect],
    payload: bytes,
    event: VolumeEvent | TrueDetectEvent,
) -> None:
    command = command_type.create_from_mqtt(payload)
    bus = Mock(spec_set=EventBus)
    command.handle_mqtt_p2p(bus, b'{"body":{"code":0,"msg":"ok"}}')
    bus.notify.assert_any_call(event)


async def test_named_switch_partial_notification() -> None:
    info = _device_info()
    caps = info.capabilities
    assert caps.settings.switch_state is not None
    assert caps.clean.continuous is not None
    assert caps.settings.carpet_auto_fan_boost is not None
    bus = EventBus(AsyncMock(), caps)
    assert (
        GetSwitchState.handle(
            bus,
            {"body": {"data": {"BreakPoint": 1, "CarpetPressure": 0, "unknown": 7}}},
        ).state
        == HandlingState.SUCCESS
    )
    decoder = get_message("onSwitchState", info)
    assert decoder is GetSwitchState
    assert (
        decoder.handle(bus, {"body": {"data": {"CarpetPressure": 1}}}).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(SwitchStateEvent) == SwitchStateEvent(
        {"BreakPoint": 1, "CarpetPressure": 1, "unknown": 7}
    )
    assert bus.get_last_event(ContinuousCleaningEvent) == ContinuousCleaningEvent(True)
    assert bus.get_last_event(CarpetAutoFanBoostEvent) == CarpetAutoFanBoostEvent(True)
    assert caps.clean.continuous.set(False) == SetSwitchState(
        SwitchFunction.CONTINUOUS_CLEANING, 0
    )
    await bus.teardown()


@pytest.mark.parametrize(
    ("phase", "paused", "operation", "control", "allowed"),
    [
        ("washing", 0, StationAction.WASH_MOP, StationControl.PAUSE, True),
        ("washing", 1, StationAction.WASH_MOP, StationControl.RESUME, True),
        ("washing", 0, StationAction.WASH_MOP, StationControl.STOP, True),
        ("spinDrying", 0, StationAction.WASH_MOP, StationControl.STOP, False),
        ("emptying", 0, StationAction.EMPTY_DUSTBIN, StationControl.STOP, False),
        ("goEmptying", 0, StationAction.EMPTY_DUSTBIN, StationControl.PAUSE, True),
        ("drying", 0, StationAction.DRY_MOP, StationControl.STOP, True),
        ("drying", 0, StationAction.DRY_MOP, StationControl.PAUSE, False),
        ("goDrying", 1, StationAction.DRY_MOP, StationControl.RESUME, True),
        ("washing", 0, StationAction.DRY_MOP, StationControl.STOP, False),
        ("idle", 0, StationAction.WASH_MOP, StationControl.STOP, False),
    ],
)
async def test_station_control(
    phase: str,
    paused: int,
    operation: StationAction,
    control: StationControl,
    allowed: bool,
) -> None:
    station = _device_info().capabilities.station
    assert station is not None
    assert station.control is not None
    work = {
        "paused": paused,
        "robotState": {
            "state": "cleaning",
            "cleanState": {"cid": 91, "type": "freeClean", "entrust": 0},
        },
        "stationState": {"state": phase, "trigger": "app"},
    }
    responses = [work, {}] if allowed else [work]
    calls, bus = await _execute_profile_command(
        station.control.execute(operation, control), responses
    )
    assert [call["cmdName"] for call in calls] == (
        ["getWorkState", "stationAction"] if allowed else ["getWorkState"]
    )
    if allowed:
        assert calls[-1]["payload"]["body"]["data"] == {
            "act": control.value,
            "type": operation.value,
        }
    assert bus.get_last_event(WorkStateEvent) == WorkStateEvent(work)
    await bus.teardown()


async def test_station_native_phase_does_not_end_mission() -> None:
    data = {
        "paused": 0,
        "robotState": {
            "state": "cleaning",
            "cleanState": {"cid": 91, "type": "freeClean", "entrust": 0},
        },
        "stationState": {"state": "spinDrying", "trigger": "app"},
    }
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onWorkState", info)
    assert decoder is not None
    assert decoder.handle(bus, {"body": {"data": data}}).state == HandlingState.SUCCESS
    assert bus.get_last_event(StateEvent) == StateEvent(State.DOCKED)
    assert bus.get_last_event(StationEvent) == StationEvent(StationState.WASHING_MOP)
    assert bus.get_last_event(WorkStateEvent) == WorkStateEvent(data)
    await bus.teardown()


@pytest.mark.parametrize(
    ("operation", "robot", "phase", "charging", "boiler", "expected"),
    [
        (
            StationAction.DRAIN_BOILER,
            "idle",
            "idle",
            1,
            1,
            ["getWorkState", "getChargeState", "getStationInfo", "stationAction"],
        ),
        (
            StationAction.DRAIN_BOILER,
            "idle",
            "drying",
            2,
            1,
            ["getWorkState", "getChargeState", "getStationInfo", "stationAction"],
        ),
        (
            StationAction.DRAIN_BOILER,
            "idle",
            "idle",
            1,
            0,
            ["getWorkState", "getChargeState", "getStationInfo"],
        ),
        (StationAction.DRAIN_BOILER, "cleaning", "idle", 1, 1, ["getWorkState"]),
        (
            StationAction.DRAINAGE,
            "cleaning",
            "washing",
            1,
            0,
            ["getWorkState", "getChargeState", "stationAction"],
        ),
        (
            StationAction.DRAINAGE,
            "idle",
            "idle",
            0,
            0,
            ["getWorkState", "getChargeState"],
        ),
        (
            StationAction.ROBOT_SELF_CLEAN,
            "idle",
            "idle",
            2,
            0,
            ["getWorkState", "getChargeState", "stationAction"],
        ),
        (StationAction.ROBOT_SELF_CLEAN, "idle", "drying", 1, 0, ["getWorkState"]),
    ],
)
async def test_station_maintenance(
    operation: StationAction,
    robot: str,
    phase: str,
    charging: int,
    boiler: int,
    expected: list[str],
) -> None:
    station = _device_info().capabilities.station
    assert station is not None
    assert station.maintenance is not None
    assert operation in station.maintenance.types
    responses: dict[str, dict[str, Any]] = {
        "getWorkState": {
            "paused": 0,
            "robotState": {"state": robot},
            "stationState": {"state": phase},
        },
        "getChargeState": {
            "isCharging": charging,
            "chargeRate": 6,
            "mode": "autoEmpty",
        },
        "getStationInfo": {"boilerDrain": boiler},
        "stationAction": {},
    }
    calls, bus = await _execute_profile_command(
        station.maintenance.execute(operation), [responses[name] for name in expected]
    )
    assert [call["cmdName"] for call in calls] == expected
    if expected[-1] == "stationAction":
        assert calls[-1]["payload"]["body"]["data"] == {
            "act": 1,
            "type": operation.value,
        }
    await bus.teardown()


@pytest.mark.parametrize(
    ("phase", "allowed"),
    [("idle", True), ("drying", True), ("deebotSelfClean", True), ("washing", False)],
)
async def test_empty_robot_water_tank(phase: str, allowed: bool) -> None:
    station = _device_info().capabilities.station
    assert station is not None
    assert station.empty_robot_water_tank is not None
    data = {
        "paused": 0,
        "robotState": {"state": "idle"},
        "stationState": {"state": phase},
    }
    calls, bus = await _execute_profile_command(
        station.empty_robot_water_tank.execute(), [data, {}] if allowed else [data]
    )
    assert [call["cmdName"] for call in calls] == (
        ["getWorkState", "waterTankEmpty"] if allowed else ["getWorkState"]
    )
    if allowed:
        assert calls[-1]["payload"]["body"]["data"] == {"act": "start"}
    await bus.teardown()


@pytest.mark.parametrize(
    ("operation", "robot", "phase", "water", "dock", "expected"),
    [
        (
            StationAction.EMPTY_DUSTBIN,
            "idle",
            "idle",
            1,
            0,
            ["getWorkState", "stationAction"],
        ),
        (
            StationAction.WASH_MOP,
            "cleaning",
            "idle",
            1,
            0,
            ["getWorkState", "getWaterInfo", "stationAction"],
        ),
        (
            StationAction.WASH_MOP,
            "idle",
            "goCharging",
            1,
            0,
            ["getWorkState", "getWaterInfo", "stationAction"],
        ),
        (
            StationAction.WASH_MOP,
            "idle",
            "idle",
            0,
            1,
            ["getWorkState", "getWaterInfo"],
        ),
        (StationAction.WASH_MOP, "idle", "drying", 1, 1, ["getWorkState"]),
        (
            StationAction.DRY_MOP,
            "idle",
            "idle",
            1,
            2,
            ["getWorkState", "getWaterInfo", "getChargeState", "stationAction"],
        ),
        (
            StationAction.DRY_MOP,
            "idle",
            "idle",
            1,
            0,
            ["getWorkState", "getWaterInfo", "getChargeState"],
        ),
        (StationAction.DRY_MOP, "idle", "idle", 0, 1, ["getWorkState", "getWaterInfo"]),
        (StationAction.EMPTY_DUSTBIN, "idle", "washing", 1, 1, ["getWorkState"]),
    ],
)
async def test_station_standard_start(
    operation: StationAction,
    robot: str,
    phase: str,
    water: int,
    dock: int,
    expected: list[str],
) -> None:
    station = _device_info().capabilities.station
    assert station is not None
    responses: dict[str, dict[str, Any]] = {
        "getWorkState": {
            "paused": 0,
            "robotState": {"state": robot},
            "stationState": {"state": phase},
        },
        "getWaterInfo": {"enable": water},
        "getChargeState": {"isCharging": dock},
        "stationAction": {},
    }
    calls, bus = await _execute_profile_command(
        station.action.execute(operation), [responses[name] for name in expected]
    )
    assert [call["cmdName"] for call in calls] == expected
    if expected[-1] == "stationAction":
        assert calls[-1]["payload"]["body"]["data"] == {
            "act": 1,
            "type": operation.value,
        }
    await bus.teardown()


@pytest.mark.parametrize(
    ("phase", "operation", "control", "paused", "allowed"),
    [
        ("selfCleaning", StationAction.CLEAN_BASE, StationControl.STOP, 0, True),
        ("cooling", StationAction.COOLING, StationControl.STOP, 0, True),
        ("reCharging", StationAction.RECHARGING, StationControl.PAUSE, 0, False),
        ("reCharging", StationAction.RECHARGING, StationControl.STOP, 0, True),
        (
            "goSuperCharging",
            StationAction.GO_SUPER_CHARGING,
            StationControl.PAUSE,
            0,
            True,
        ),
        (
            "goSuperCharging",
            StationAction.GO_SUPER_CHARGING,
            StationControl.RESUME,
            1,
            True,
        ),
        (
            "deebotSelfClean",
            StationAction.ROBOT_SELF_CLEAN,
            StationControl.STOP,
            0,
            True,
        ),
        ("cooling", StationAction.RECHARGING, StationControl.STOP, 0, False),
    ],
)
async def test_station_complementary_control(
    phase: str,
    operation: StationAction,
    control: StationControl,
    paused: int,
    allowed: bool,
) -> None:
    station = _device_info().capabilities.station
    assert station is not None
    assert station.control is not None
    work = {
        "paused": paused,
        "robotState": {"state": "idle"},
        "stationState": {"state": phase},
    }
    calls, bus = await _execute_profile_command(
        station.control.execute(operation, control), [work, {}] if allowed else [work]
    )
    assert [call["cmdName"] for call in calls] == (
        ["getWorkState", "stationAction"] if allowed else ["getWorkState"]
    )
    if allowed:
        assert calls[-1]["payload"]["body"]["data"] == {
            "act": control.value,
            "type": operation.value,
        }
    await bus.teardown()


@pytest.mark.parametrize(
    ("robot", "phase"),
    [
        ("video", "idle"),
        ("video", "goCharging"),
        ("video", "drying"),
        ("mapping", "goCharging"),
        ("mapping", "washing"),
        ("moving", "idle"),
    ],
)
async def test_native_work_axes_preserved(robot: str, phase: str) -> None:
    info = _device_info()
    decoder = get_message("onWorkState", info)
    assert decoder is not None
    bus = EventBus(AsyncMock(), info.capabilities)
    data = {
        "paused": 0,
        "robotState": {"state": robot, "videoState": {"type": "patrolling"}},
        "stationState": {"state": phase},
    }
    assert decoder.handle(bus, {"body": {"data": data}}).state == HandlingState.SUCCESS
    assert bus.get_last_event(WorkStateEvent) == WorkStateEvent(data)
    assert bus.get_last_event(StateEvent) is None
    await bus.teardown()


@pytest.mark.parametrize(
    ("robot", "dock"), [("video", 0), ("video", 2), ("mapping", 0), ("mapping", 1)]
)
async def test_station_start_in_video_or_mapping(robot: str, dock: int) -> None:
    station = _device_info().capabilities.station
    assert station is not None
    work = {
        "paused": 0,
        "robotState": {"state": robot},
        "stationState": {"state": "idle"},
    }
    responses: list[dict[str, Any]] = [work, {"enable": 1}, {"isCharging": dock}]
    if dock:
        responses.append({})
    calls, bus = await _execute_profile_command(
        station.action.execute(StationAction.WASH_MOP), responses
    )
    assert [call["cmdName"] for call in calls] == (
        ["getWorkState", "getWaterInfo", "getChargeState", "stationAction"]
        if dock
        else ["getWorkState", "getWaterInfo", "getChargeState"]
    )
    await bus.teardown()


@pytest.mark.parametrize(
    ("setting", "value", "expected"),
    [
        (WashSetting.MODE, 0, {"mode": 0}),
        (WashSetting.MODE, 3, {"mode": 3}),
        (WashSetting.FREQUENCY_MODE, 2, {"wiseMode": 2, "interval": 15}),
        (WashSetting.INTERVAL, 25, {"wiseMode": 0, "interval": 25}),
        (WashSetting.DRY_MOP, 0, {"dryMop": 0}),
    ],
)
async def test_native_wash_settings(
    setting: WashSetting, value: int, expected: dict[str, int]
) -> None:
    station = _device_info().capabilities.station
    assert station is not None
    assert station.wash_info is not None
    initial = {
        "amount": 1,
        "duration": 60,
        "dryMop": 1,
        "mode": 2,
        "interval": 15,
        "wiseMode": 1,
    }
    after = {**initial, **expected}
    responses = (
        [initial, {}, after] if setting == WashSetting.FREQUENCY_MODE else [{}, after]
    )
    if setting == WashSetting.INTERVAL:
        interval = _device_info().capabilities.settings.mop_auto_wash_frequency
        assert interval is not None
        command = interval.set(value)
    else:
        capability = {
            WashSetting.MODE: station.wash_info.mode,
            WashSetting.FREQUENCY_MODE: station.wash_info.frequency_mode,
            WashSetting.DRY_MOP: station.wash_info.dry_mop,
        }[setting]
        assert capability is not None
        command = capability.set(value)
    calls, bus = await _execute_profile_command(command, responses)
    writes = [row for row in calls if row["cmdName"] == "setWashInfo"]
    assert len(writes) == 1
    assert writes[0]["payload"]["body"]["data"] == expected
    assert bus.get_last_event(WashInfoEvent) == WashInfoEvent(after)
    await bus.teardown()


@pytest.mark.parametrize("interval", ["missing", None, "", 0, 20, 10, 15, 25])
@pytest.mark.parametrize("wrapped", [True, False])
async def test_wise_mode_preserves_interval_or_uses_h5_default(
    interval: int | str | None, wrapped: bool
) -> None:
    station = _device_info().capabilities.station
    assert station is not None
    assert station.wash_info is not None
    assert station.wash_info.frequency_mode is not None
    initial: dict[str, Any] = {"wiseMode": 1}
    if interval != "missing":
        initial["interval"] = interval
    expected = {"wiseMode": 2, "interval": initial.get("interval") or 25}
    calls, bus = await _execute_profile_command(
        station.wash_info.frequency_mode.set(2),
        [initial, {}, expected],
        wrapped=wrapped,
    )
    assert [row["cmdName"] for row in calls] == [
        "getWashInfo",
        "setWashInfo",
        "getWashInfo",
    ]
    assert calls[1]["payload"]["body"]["data"] == expected
    assert bus.get_last_event(WashInfoEvent) == WashInfoEvent(expected)
    await bus.teardown()


def test_wash_interval_choices() -> None:
    settings = _device_info().capabilities.settings
    assert settings is not None
    capability = settings.mop_auto_wash_frequency
    assert isinstance(capability, CapabilitySetTypes)
    assert capability.types == (10, 15, 25)
    for interval in (11, 20, 24):
        with pytest.raises(ValueError, match="Unsupported wash setting"):
            capability.set(interval)


async def test_wash_partial_notification_preserves_other_fields() -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    initial = {
        "amount": 1,
        "duration": 60,
        "dryMop": 1,
        "mode": 2,
        "interval": 15,
        "wiseMode": 2,
    }
    assert (
        GetMopAutoWashFrequency.handle(bus, {"body": {"data": initial}}).state
        == HandlingState.SUCCESS
    )
    decoder = get_message("onWashInfo", info)
    assert decoder is GetMopAutoWashFrequency
    assert (
        decoder.handle(bus, {"body": {"data": {"dryMop": 0}}}).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(WashInfoEvent) == WashInfoEvent({**initial, "dryMop": 0})
    assert bus.get_last_event(MopAutoWashFrequencyEvent) == MopAutoWashFrequencyEvent(
        15
    )
    await bus.teardown()


def test_composite_wash_mqtt_refresh() -> None:
    command = SetNativeWashInfo.create_from_mqtt(
        b'{"body":{"data":{"wiseMode":2,"interval":15}}}'
    )
    bus = Mock(spec_set=EventBus)
    bus.capabilities = _device_info().capabilities
    command.handle_mqtt_p2p(bus, b'{"body":{"code":0,"msg":"ok"}}')
    bus.request_refresh.assert_called_once_with(WashInfoEvent)


@pytest.mark.parametrize("duration", [120, 180, 240])
async def test_native_drying_duration(duration: int) -> None:
    info = _device_info()
    station = info.capabilities.station
    assert station is not None
    assert station.drying_duration is not None
    assert station.drying_duration.set(duration) == SetDryingDuration(duration)
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onDryingDuration", info)
    assert decoder is not None
    assert (
        decoder.handle(bus, {"body": {"data": {"duration": duration}}}).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(DryingDurationEvent) == DryingDurationEvent(duration)
    await bus.teardown()


async def test_wash_ack_with_delayed_state_keeps_success() -> None:
    info = _device_info()
    station = info.capabilities.station
    assert station is not None
    assert station.wash_info is not None
    bus = EventBus(AsyncMock(), info.capabilities)
    auth = Mock(spec_set=Authenticator)
    auth.authenticate = AsyncMock(return_value=Credentials("token", "user", 9999))
    auth.post_authenticated = AsyncMock(
        side_effect=[
            get_request_json(get_success_body(data))[0]
            for data in ({}, {"interval": 20, "wiseMode": 2})
        ]
    )
    device = ApiDeviceInfo(
        {
            "company": "company",
            "did": "did",
            "name": "name",
            "nick": "nick",
            "resource": "resource",
            "class": "298z64",
        }
    )
    interval = info.capabilities.settings.mop_auto_wash_frequency
    assert interval is not None
    result = await interval.set(25).execute(auth, device, bus)
    assert result.device_reached
    assert bus.get_last_event(WashInfoEvent) == WashInfoEvent(
        {"interval": 20, "wiseMode": 2}
    )
    await bus.teardown()


@pytest.mark.parametrize("enabled", [False, True])
async def test_auto_add_cleaner(enabled: bool) -> None:
    info = _device_info()
    station = info.capabilities.station
    assert station is not None
    capability = station.auto_add_cleaner
    assert capability is not None
    assert capability.get == [GetAutoAddCleaner()]
    command = capability.set(enabled)
    assert command == SetAutoAddCleaner(enabled)
    assert SetAutoAddCleaner.create_from_mqtt(
        b'{"body":{"data":{"enable":1}}}'
    ) == SetAutoAddCleaner(True)
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onCfState", info)
    assert decoder is GetAutoAddCleaner
    assert (
        GetAutoAddCleaner.handle(
            bus, {"body": {"data": {"enable": 1, "state": 0, "error": [0]}}}
        ).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(AutoAddCleanerEvent) == AutoAddCleanerEvent(True, 0, (0,))
    assert (
        decoder.handle(bus, {"body": {"data": {"enable": int(enabled)}}}).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(AutoAddCleanerEvent) == AutoAddCleanerEvent(
        enabled, 0, (0,)
    )
    await bus.teardown()


def test_composite_setting_wiring() -> None:
    caps = _device_info().capabilities
    assert caps.station is not None
    assert caps.station.super_charge is not None
    assert caps.station.super_charge.get == [GetSuperCharge()]
    assert caps.station.super_charge.set is SetSuperCharge
    assert caps.settings.mop_expand is not None
    assert caps.settings.mop_expand.get == [GetMopExpand()]
    assert caps.settings.mop_expand.set is SetMopExpand
    assert caps.station.charge_time is not None
    assert caps.station.charge_time.get == [GetChargeTime()]
    assert caps.station.charge_time.set is SetChargeTime


@pytest.mark.parametrize(
    ("command", "get_name", "set_name", "initial", "expected"),
    [
        (
            SetSuperCharge(False),
            "getReCharge",
            "setReCharge",
            {"enable": 1, "level": 1},
            {"enable": 0, "level": 1},
        ),
        (
            SetMopExpand(False),
            "getMopExpandState",
            "setMopExpandState",
            {"enable": 1, "level": 1},
            {"enable": 0, "level": 1},
        ),
        (
            SetChargeTime(False),
            "getChargeTime",
            "setChargeTime",
            {"enable": 1, "start": "22:30", "end": "06:00"},
            {"enable": 0, "start": "22:30", "end": "06:00"},
        ),
        (
            SetChargeTime(True, "23:00"),
            "getChargeTime",
            "setChargeTime",
            {"enable": 1, "start": "22:30", "end": "06:00"},
            {"enable": 1, "start": "23:00", "end": "06:00"},
        ),
    ],
)
async def test_composite_setting_preserves_current_values(
    command: Command,
    get_name: str,
    set_name: str,
    initial: dict[str, Any],
    expected: dict[str, Any],
) -> None:
    calls, bus = await _execute_profile_command(command, [initial, {}])
    assert [call["cmdName"] for call in calls] == [get_name, set_name]
    assert calls[1]["payload"]["body"]["data"] == expected
    await bus.teardown()


@pytest.mark.parametrize(
    ("command", "get_name", "initial"),
    [
        (SetSuperCharge(False), "getReCharge", {"enable": 1, "level": 5}),
        (SetMopExpand(False), "getMopExpandState", {"enable": 1, "level": None}),
        (
            SetChargeTime(False),
            "getChargeTime",
            {"enable": 1, "start": "", "end": "06:00"},
        ),
    ],
)
async def test_composite_setting_does_not_guess(
    command: Command,
    get_name: str,
    initial: dict[str, Any],
) -> None:
    calls, bus = await _execute_profile_command(command, [initial])
    assert [call["cmdName"] for call in calls] == [get_name]
    await bus.teardown()


@pytest.mark.parametrize(
    ("name", "payload", "event"),
    [
        ("onReCharge", {"enable": 0, "level": 0}, SuperChargeEvent(False, 0)),
        ("onMopExpandState", {"enable": 0, "level": 1}, MopExpandEvent(False, 1)),
        (
            "onChargeTime",
            {"enable": 1, "start": "22:30", "end": "06:00"},
            ChargeTimeEvent(True, "22:30", "06:00"),
        ),
    ],
)
async def test_composite_setting_push(
    name: str, payload: dict[str, Any], event: Event
) -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message(name, info)
    assert decoder is not None
    assert (
        decoder.handle(bus, {"body": {"data": payload}}).state == HandlingState.SUCCESS
    )
    assert bus.get_last_event(type(event)) == event
    await bus.teardown()


def test_intelligence_wiring() -> None:
    settings = _device_info().capabilities.settings
    assert settings.particulate_cleaning is not None
    assert settings.particulate_cleaning.get == [GetAICleanItems()]
    assert settings.particulate_cleaning.set is SetParticulateCleaning
    assert settings.work_light is not None
    assert settings.work_light.get == [GetFillLight()]
    assert settings.work_light.set is SetWorkLight


@pytest.mark.parametrize(
    ("enabled", "conflict", "resolve", "expected"),
    [
        (True, 0, False, [{"type": 1, "state": 1}]),
        (True, 1, True, [{"type": 1, "state": 1}, {"type": 3, "state": 0}]),
        (True, 1, False, None),
        (True, None, True, None),
        (True, None, False, None),
        (True, 2, False, None),
        (False, 1, False, [{"type": 1, "state": 0}]),
    ],
)
async def test_particulate_conflict(
    enabled: bool,
    conflict: int | None,
    resolve: bool,
    expected: list[dict[str, int]] | None,
) -> None:
    initial = {"items": [{"type": 1, "state": 0}, {"type": 4, "state": 0}]}
    if conflict is not None:
        initial["items"].append({"type": 3, "state": conflict})
    responses = [initial] if enabled else []
    if expected is not None:
        responses.append({})
    calls, bus = await _execute_profile_command(
        SetParticulateCleaning(enabled, resolve), responses
    )
    names = ["getAICleanItemState"] if enabled else []
    if expected is not None:
        names.append("setAICleanItemState")
        assert calls[-1]["payload"]["body"]["data"] == {"items": expected}
    assert [call["cmdName"] for call in calls] == names
    await bus.teardown()


@pytest.mark.parametrize("enabled", [True, False])
async def test_work_light_preserves_configuration(enabled: bool) -> None:
    initial = {"level": 1, "videoMode": 2, "workMode": 1}
    calls, bus = await _execute_profile_command(SetWorkLight(enabled), [initial, {}])
    assert [call["cmdName"] for call in calls] == ["getFillLight", "setFillLight"]
    assert calls[-1]["payload"]["body"]["data"] == {**initial, "workMode": int(enabled)}
    await bus.teardown()


async def test_work_light_with_native_minimal_configuration() -> None:
    calls, bus = await _execute_profile_command(
        SetWorkLight(False), [{"workMode": 1}, {}]
    )
    assert [call["cmdName"] for call in calls] == ["getFillLight", "setFillLight"]
    assert calls[-1]["payload"]["body"]["data"] == {"workMode": 0}
    await bus.teardown()


async def test_work_light_without_configuration() -> None:
    calls, bus = await _execute_profile_command(SetWorkLight(False), [{}])
    assert [call["cmdName"] for call in calls] == ["getFillLight"]
    await bus.teardown()


async def test_intelligence_notifications() -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    ai = get_message("onAICleanItemState", info)
    light = get_message("onFillLight", info)
    assert ai is GetAICleanItems
    assert light is GetFillLight
    ai.handle(
        bus,
        {
            "body": {
                "data": {
                    "items": [
                        {"type": 1, "state": 1},
                        {"type": 3, "state": 0},
                        {"type": 4, "state": 0},
                        {"type": 5, "state": 0},
                    ]
                }
            }
        },
    )
    ai.handle(bus, {"body": {"data": {"items": [{"type": 1, "state": 0}]}}})
    assert bus.get_last_event(AICleanItemsEvent) == AICleanItemsEvent(
        {1: 0, 3: 0, 4: 0, 5: 0}
    )
    light.handle(bus, {"body": {"data": {"level": 1, "videoMode": 2, "workMode": 1}}})
    light.handle(bus, {"body": {"data": {"workMode": 0}}})
    assert bus.get_last_event(FillLightEvent) == FillLightEvent(
        {"level": 1, "videoMode": 2, "workMode": 0}
    )
    await bus.teardown()


def test_intelligence_mqtt_commands() -> None:
    assert SetAICleanItems.create_from_mqtt(
        b'{"body":{"data":{"items":[{"type":1,"state":1}]}}}'
    ) == SetAICleanItems([{"type": 1, "state": 1}])
    assert SetFillLight.create_from_mqtt(
        b'{"body":{"data":{"level":1,"videoMode":2,"workMode":0}}}'
    ) == SetFillLight({"level": 1, "videoMode": 2, "workMode": 0})


def test_native_telemetry_wiring() -> None:
    caps = _device_info().capabilities
    assert caps.stats.progress is not None
    assert caps.stats.progress.get == [GetWorkProgressReport()]
    assert caps.reminder is not None
    assert caps.reminder.get == [GetReminder()]
    assert caps.sleep is not None
    assert caps.sleep.get == [GetSleep()]


@pytest.mark.parametrize(
    ("name", "payload", "event"),
    [
        ("onWorkProgressReport", {"clean": 100}, WorkProgressEvent(100, None, None)),
        ("onSleep", {"enable": 1}, SleepEvent(True)),
        ("onReminder", {"code": [2, 5]}, ReminderEvent((2, 5))),
    ],
)
async def test_native_telemetry_notifications(
    name: str, payload: dict[str, Any], event: Event
) -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message(name, info)
    assert decoder is not None
    assert (
        decoder.handle(bus, {"body": {"data": payload}}).state == HandlingState.SUCCESS
    )
    assert bus.get_last_event(type(event)) == event
    assert bus.get_last_event(ReportStatsEvent) is None
    assert bus.get_last_event(StateEvent) is None
    await bus.teardown()


def test_consumables_exact_types() -> None:
    capability = _device_info().capabilities.life_span
    expected = (
        LifeSpan.BRUSH,
        JsonLifeSpan.BRUSH_COVER,
        LifeSpan.CLEANING_SOLUTION,
        LifeSpan.DUST_BAG,
        LifeSpan.DUST_BUCKET,
        LifeSpan.DUST_CONTAINER_FILTER,
        LifeSpan.FILTER,
        LifeSpan.HEAVY_DUTY_CLEANING_SOLUTION,
        JsonLifeSpan.REPLACEABLE_MOP_WASHING_TRAY,
        LifeSpan.ROUND_MOP,
        LifeSpan.SIDE_BRUSH,
        LifeSpan.UNIT_CARE,
    )
    assert capability.types == expected
    assert capability.get == [GetLifeSpan(list(expected))]
    assert LifeSpan.STRAINER not in capability.types
    for item in expected:
        assert capability.reset(item) == ResetJsonLifeSpan(item)


@pytest.mark.parametrize(
    ("command", "initial", "expected"),
    [
        (SetSuperCharge(False), {"enable": 1, "level": 1}, {"enable": 0, "level": 1}),
        (SetMopExpand(False), {"enable": 1, "level": 1}, {"enable": 0, "level": 1}),
        (
            SetChargeTime(False),
            {"enable": 1, "start": "22:30", "end": "06:00"},
            {"enable": 0, "start": "22:30", "end": "06:00"},
        ),
        (
            SetParticulateCleaning(True),
            {"items": [{"type": 1, "state": 0}, {"type": 3, "state": 0}]},
            {"items": [{"type": 1, "state": 1}]},
        ),
        (SetWorkLight(False), {"workMode": 1, "level": 1}, {"workMode": 0, "level": 1}),
    ],
)
async def test_native_unwrapped_response(
    command: Command,
    initial: dict[str, Any],
    expected: dict[str, Any],
) -> None:
    calls, bus = await _execute_profile_command(command, [initial, {}], wrapped=False)
    assert len(calls) == 2
    assert calls[-1]["payload"]["body"]["data"] == expected
    await bus.teardown()


def test_map_edit_capabilities() -> None:
    capability = _device_info().capabilities.map
    assert capability is not None
    assert capability.rename_room is not None
    assert capability.rename_room.execute is RenameRoom
    assert capability.merge_rooms is not None
    assert capability.merge_rooms.execute is MergeRooms
    assert capability.divide_room is not None
    assert capability.divide_room.execute is DivideRoom
    assert capability.set_restricted_zone is not None
    assert capability.set_restricted_zone.execute is SetRestrictedZone
    assert capability.delete_restricted_zone is not None
    assert capability.delete_restricted_zone.execute is DeleteRestrictedZone


def test_map_feature_capabilities() -> None:
    capability = _device_info().capabilities.map
    assert capability is not None
    assert capability.features is not None
    assert capability.features.execute is GetMapSetV2Paged
    assert capability.room_sequence is not None
    assert capability.room_sequence.execute is SetRoomSequence
    assert capability.room_material is not None
    assert capability.room_material.execute is SetRoomMaterial
    assert capability.pet_areas is not None
    assert capability.pet_areas.execute is SetPetAreas
    assert capability.set_carpet is not None
    assert capability.set_carpet.execute is SetCarpet
    assert capability.add_full_carpet is not None
    assert capability.add_full_carpet.execute is AddFullCarpet
    assert capability.set_full_carpet is not None
    assert capability.set_full_carpet.execute is SetFullCarpet
    assert capability.delete_carpet is not None
    assert capability.delete_carpet.execute is DeleteCarpet
    assert capability.furniture is not None
    assert capability.furniture.execute is GetFurnitureInfoV2
    assert capability.set_furniture is not None
    assert capability.set_furniture.execute is SetFurniture
    assert capability.delete_furniture is not None
    assert capability.delete_furniture.execute is DeleteFurniture


@pytest.mark.parametrize("kind", list(MapFeatureType))
async def test_map_feature_notification(kind: MapFeatureType) -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onMapSet_V2", info)
    assert decoder is not None
    result = decoder.handle(bus, {"body": {"data": {"mid": "42", "type": kind.value}}})
    assert result.requested_commands == [GetMapSetV2Paged("42", kind)]
    await bus.teardown()


async def test_furniture_notifications() -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onFurnitureInfo_V2", info)
    assert decoder is not None
    assert (
        decoder.handle(
            bus, {"body": {"data": {"mid": "42", "info": [{"fid": 7}]}}}
        ).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(FurnitureEvent) == FurnitureEvent("42", [{"fid": 7}])
    decoder = get_message("onFurnitureInfoUpdate", info)
    assert decoder is not None
    assert decoder.handle(
        bus, {"body": {"data": {"mid": "42"}}}
    ).requested_commands == [GetFurnitureInfoV2("42")]
    await bus.teardown()


def test_map_management_capabilities() -> None:
    capability = _device_info().capabilities.map
    assert capability is not None
    assert capability.cached_details is not None
    assert capability.cached_details.get == [GetCachedMapInfo()]
    assert capability.rename is not None
    assert capability.rename.execute is RenameMap
    assert capability.rotate is not None
    assert capability.rotate.execute is RotateMap
    assert capability.select is not None
    assert capability.select.execute is SelectMap
    assert capability.backup is not None
    assert capability.backup.execute is BackupMap
    assert capability.restore is not None
    assert capability.restore.execute is RestoreMap
    assert capability.replace is not None
    assert capability.replace.execute is ReplaceMap
    assert capability.save is not None
    assert capability.save.execute is SaveMap
    assert capability.delete is not None
    assert capability.delete.execute is DeleteMap
    assert capability.clear_building_map is not None
    assert capability.clear_building_map.execute is ClearBuildingMap
    assert capability.set_structural_feature is not None
    assert capability.set_structural_feature.execute is SetStructuralFeature
    assert capability.delete_structural_feature is not None
    assert capability.delete_structural_feature.execute is DeleteStructuralFeature
    assert capability.set_outline is not None
    assert capability.set_outline.execute is SetMapOutline
    assert capability.remove_room is not None
    assert capability.remove_room.execute is RemoveRoom
    assert capability.realtime_areas is not None
    assert capability.realtime_areas.execute is GetRealtimeAreas


async def test_cached_map_details_notification() -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onCachedMapInfo", info)
    assert decoder is not None
    maps = [
        {
            "mid": "42",
            "backupId": "43",
            "using": 1,
            "userUsing": 1,
            "built": 1,
            "name": "Maison",
        }
    ]
    result = decoder.handle(bus, {"body": {"data": {"enable": 0, "info": maps}}})
    assert result.state == HandlingState.SUCCESS
    assert bus.get_last_event(CachedMapDetailsEvent) == CachedMapDetailsEvent(maps, 0)
    await bus.teardown()


async def test_realtime_area_notification() -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onRealtimeAreas", info)
    assert decoder is not None
    assert (
        decoder.handle(
            bus, {"body": {"data": {"mid": "42", "info": [["9;0,0;100,100"]]}}}
        ).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(RealtimeAreasEvent) == RealtimeAreasEvent(
        "42", ["9;0,0;100,100"]
    )
    await bus.teardown()


def test_native_scenarios_capabilities() -> None:
    caps = _device_info().capabilities
    assert caps.clean.quick_commands is not None
    assert caps.clean.quick_commands.get == [GetQuickCommand()]
    assert caps.clean.save_quick_command is not None
    assert caps.clean.save_quick_command.execute is SaveQuickCommand
    assert caps.clean.delete_quick_command is not None
    assert caps.clean.delete_quick_command.execute is DeleteQuickCommand
    assert caps.clean.sort_quick_commands is not None
    assert caps.clean.sort_quick_commands.execute is SortQuickCommands
    assert caps.clean.start_quick_command is not None
    assert caps.clean.start_quick_command.execute is CleanQuickCommand
    assert caps.clean.task_queue is not None
    assert caps.clean.task_queue.get == [GetCleanTaskQueue()]
    assert caps.map is not None
    assert caps.map.resolve_expansion is not None
    assert caps.map.resolve_expansion.execute is ResolveMapExpansion


@pytest.mark.parametrize("wrapped", [True, False])
async def test_quick_command_notification(wrapped: bool) -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    initial = [
        {"mid": "42", "array": [{"qcid": "17"}]},
        {"mid": "43", "array": [{"qcid": "18"}]},
    ]
    bus.notify(QuickCommandEvent(initial))
    decoder = get_message("onQuickCommand", info)
    assert decoder is not None
    update = {"mid": "42", "array": []}
    assert (
        decoder.handle(
            bus, {"body": {"data": {"data": [update]} if wrapped else [update]}}
        ).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(QuickCommandEvent) == QuickCommandEvent(
        [update, initial[1]]
    )
    await bus.teardown()


async def test_queue_notification_is_not_completion() -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onCleanTaskQueue", info)
    assert decoder is not None
    assert (
        decoder.handle(bus, {"body": {"data": {"infoSize": 2, "info": ""}}}).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(CleanTaskQueueEvent) == CleanTaskQueueEvent([])
    assert bus.get_last_event(StateEvent) is None
    assert bus.get_last_event(ReportStatsEvent) is None
    await bus.teardown()


def test_planning_capabilities() -> None:
    caps = _device_info().capabilities
    assert caps.clean.insert_tasks is not None
    assert caps.clean.insert_tasks.execute is InsertCleanTasks
    assert caps.clean.delete_task is not None
    assert caps.clean.delete_task.execute is DeleteCleanTask
    assert caps.clean.adjust_task is not None
    assert caps.clean.adjust_task.execute is AdjustCleanTask
    assert caps.clean.schedules is not None
    assert caps.clean.schedules.get == [GetSchedule()]
    assert caps.clean.next_schedule is not None
    assert caps.clean.next_schedule.get == [GetNextSchedule()]
    assert caps.clean.save_schedule is not None
    assert caps.clean.save_schedule.execute is SaveSchedule
    assert caps.clean.enable_schedule is not None
    assert caps.clean.enable_schedule.execute is SetScheduleEnabled
    assert caps.clean.delete_schedule is not None
    assert caps.clean.delete_schedule.execute is DeleteSchedule
    assert caps.settings.quiet_hours is not None
    assert caps.settings.quiet_hours.get == [GetBlock()]
    assert caps.settings.quiet_hours.set is SetBlock
    assert caps.settings.time_zone is not None
    assert caps.settings.time_zone.get == [GetTimeZone()]
    assert caps.settings.time_zone.set is SetTimeZone


@pytest.mark.parametrize(
    ("name", "data", "event"),
    [
        ("onSched_V2", {"data": [{"sid": "17"}]}, ScheduleEvent([{"sid": "17"}])),
        ("onSched_V2", [{"sid": "17"}], ScheduleEvent([{"sid": "17"}])),
        ("onNextSched", [{"sid": "17"}], NextScheduleEvent([{"sid": "17"}])),
        (
            "onBlock",
            {"enable": 1, "start": "22:0", "end": "8:0"},
            QuietHoursEvent(True, "22:0", "8:0"),
        ),
        (
            "onTimeZone",
            {"code": "Europe/Paris", "tzm": 60},
            TimeZoneEvent("Europe/Paris", 60, None),
        ),
    ],
)
async def test_planning_notification(name: str, data: Any, event: Event) -> None:
    await _assert_native_notification(name, data, event)


def test_local_history_capability() -> None:
    caps = _device_info().capabilities.clean
    assert caps.local_records is not None
    assert caps.local_records.event is CleanRecordEvent
    assert caps.local_records.get == [GetCleanRecord()]


def test_native_video_capabilities() -> None:
    caps = _device_info().capabilities
    assert caps.map is not None
    assert caps.map.patrol_points is not None
    assert caps.map.patrol_points.execute is GetMapPoint
    assert caps.map.add_patrol_points is not None
    assert caps.map.add_patrol_points.execute is AddMapPoints
    assert caps.map.modify_patrol_points is not None
    assert caps.map.modify_patrol_points.execute is ModifyMapPoints
    assert caps.map.delete_patrol_points is not None
    assert caps.map.delete_patrol_points.execute is DeleteMapPoints
    assert caps.map.go_to_point is not None
    assert caps.map.go_to_point.execute is GoToMapPoint
    assert caps.move is not None
    assert caps.move.execute is Move
    assert caps.audio_call is not None
    assert caps.audio_call.get == [GetAudioCallState()]
    assert caps.audio_call.set is SetAudioCallState
    assert caps.video_access is not None
    assert caps.video_access.get == [GetLiveLaunchPwdState()]


@pytest.mark.parametrize(
    ("name", "data", "event"),
    [
        (
            "onMapPoint",
            {"mid": "42", "pointValue": [{"pid": 7, "x": -100, "y": 200}]},
            MapPointEvent("42", [{"pid": 7, "x": -100, "y": 200}]),
        ),
        (
            "onAudioCallState",
            {"state": 1, "clientId": "session"},
            AudioCallEvent(1, "session"),
        ),
        (
            "onLiveLaunchPwdState",
            {"enable": 3, "state": 1, "hasPwd": 1},
            LiveLaunchPwdStateEvent(3, 1, 1),
        ),
    ],
)
async def test_video_notifications(
    name: str, data: dict[str, Any], event: Event
) -> None:
    await _assert_native_notification(name, data, event)


async def test_video_access_partial_update() -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    bus.notify(LiveLaunchPwdStateEvent(3, 1, 1))
    decoder = get_message("onLiveLaunchPwdState", info)
    assert decoder is not None
    assert (
        decoder.handle(bus, {"body": {"data": {"state": 0}}}).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(LiveLaunchPwdStateEvent) == LiveLaunchPwdStateEvent(
        3, 0, 1
    )
    await bus.teardown()


def test_remaining_intelligent_settings() -> None:
    settings = _device_info().capabilities.settings
    assert settings.custom_area_mode is not None
    assert settings.custom_area_mode.get == [GetCustomAreaMode()]
    assert settings.custom_area_mode.set is SetCustomAreaMode
    assert settings.custom_area_mode.types == tuple(CustomAreaMode)
    assert settings.voice_assistant is not None
    assert settings.voice_assistant.get == [GetVoiceAssistantState()]
    assert settings.voice_life_reminder is not None
    assert settings.voice_life_reminder.execute is SetVoiceLifeReminder
    assert settings.voice_wakeup_word is not None
    assert settings.voice_wakeup_word.execute is SetVoiceWakeupWord
    assert settings.voice_package is not None
    assert settings.voice_package.get == [GetVoiceV2()]
    assert settings.voice_package.set is SetVoiceV2
    assert settings.ir_remote_demo is not None
    assert settings.ir_remote_demo.execute is StartIRRemoteDemo
    assert settings.switch_state is not None
    assert settings.switch_state.yiko_robo_gpt is not None
    assert settings.switch_state.yiko_robo_gpt.types == (0, 1)
    assert settings.switch_state.state.get == [GetSwitchState(tuple(SwitchFunction))]


@pytest.mark.parametrize(
    ("name", "data", "event"),
    [
        (
            "onCustomAreaMode",
            {"sweepMode": 2},
            CustomAreaModeEvent(CustomAreaMode.FAST),
        ),
        (
            "onVoice_V2",
            {"type": "fr", "vid": "voice1"},
            VoicePackageEvent({"type": "fr", "vid": "voice1"}),
        ),
        (
            "onVoiceAssistantState",
            {"enable": 1, "lifeRemind": 1, "wakeupWord": 2},
            VoiceAssistantStateEvent(True, 1, 2),
        ),
    ],
)
async def test_intelligent_settings_notifications(
    name: str, data: dict[str, Any], event: Event
) -> None:
    await _assert_native_notification(name, data, event)


async def test_voice_partial_ack_preserves_state() -> None:
    bus = EventBus(AsyncMock(), _device_info().capabilities)
    bus.notify(VoiceAssistantStateEvent(True, 1, 2))
    GetVoiceAssistantState.handle_set_args(bus, {"enable": 0})
    assert bus.get_last_event(VoiceAssistantStateEvent) == VoiceAssistantStateEvent(
        False, 1, 2
    )
    await bus.teardown()


def test_native_mission_telemetry_capabilities() -> None:
    caps = _device_info().capabilities
    assert caps.clean.info is not None
    assert caps.clean.info.get == [GetCleanInfoV2()]
    assert caps.clean.breakpoint_status is not None
    assert caps.clean.breakpoint_status.get == [GetBreakPointStatus()]
    assert caps.map is not None
    assert caps.map.robot_state is not None
    assert caps.map.robot_state.get == [GetRobotState()]
    assert caps.map.mop_position is not None
    assert caps.map.mop_position.get == [GetMopPos()]


@pytest.mark.parametrize(
    ("name", "data", "event"),
    [
        (
            "onCleanInfo_V2",
            {"state": "clean", "cleanState": {"content": {"type": "patrol"}}},
            CleanInfoEvent(
                {"state": "clean", "cleanState": {"content": {"type": "patrol"}}}
            ),
        ),
        ("onBreakPointStatus", {"status": 2}, BreakPointStatusEvent(2)),
        (
            "onRobotState",
            {"mid": "42", "isExpanding": 1, "expandMid": "43"},
            RobotMapStateEvent({"mid": "42", "isExpanding": 1, "expandMid": "43"}),
        ),
        (
            "onMopPos",
            {"mid": "42", "value": "-100,200;300,-400"},
            MopPositionEvent("42", "-100,200;300,-400"),
        ),
    ],
)
async def test_native_mission_telemetry_notification(
    name: str, data: dict[str, Any], event: Event
) -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message(name, info)
    assert decoder is not None
    assert decoder.handle(bus, {"body": {"data": data}}).state == HandlingState.SUCCESS
    assert bus.get_last_event(type(event)) == event
    assert bus.get_last_event(StateEvent) is None
    assert bus.get_last_event(ContinuousCleaningEvent) is None
    await bus.teardown()


def test_native_ai_and_reminder_capabilities() -> None:
    caps = _device_info().capabilities
    assert caps.map is not None
    assert caps.map.ai_map is not None
    assert caps.map.ai_map.get == [GetAIMapV2()]
    assert caps.close_reminders is not None
    assert caps.close_reminders.execute is CloseReminders


@pytest.mark.parametrize(
    ("name", "data", "event"),
    [
        (
            "onAIMap_V2",
            {"mid": "42", "cid": "17", "pointValue": [{"type": 10, "pid": 7}]},
            AIMapEvent("42", "17", [{"type": 10, "pid": 7}]),
        ),
        ("onEvt", {"code": 1083}, RobotNotificationEvent(1083)),
    ],
)
async def test_native_ai_and_robot_notification(
    name: str, data: dict[str, Any], event: Event
) -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message(name, info)
    assert decoder is not None
    assert decoder.handle(bus, {"body": {"data": data}}).state == HandlingState.SUCCESS
    assert bus.get_last_event(type(event)) == event
    assert bus.get_last_event(StateEvent) is None
    assert bus.get_last_event(ReminderEvent) is None
    await bus.teardown()


def test_native_network_capabilities() -> None:
    caps = _device_info().capabilities
    assert caps.firmware_details is not None
    assert caps.firmware_details.get == [GetDeviceInfo()]
    assert caps.saved_wifi is not None
    assert caps.saved_wifi.get == [GetWifiList()]
    assert caps.wifi_scan is not None
    assert caps.wifi_scan.execute is GetWifiScanList
    assert caps.add_wifi is not None
    assert caps.add_wifi.execute is AddWifiNetwork
    assert caps.delete_wifi is not None
    assert caps.delete_wifi.execute is DeleteWifiNetwork


async def test_wifi_scan_notification() -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onWifiScanList", info)
    assert decoder is not None
    assert (
        decoder.handle(bus, {"body": {"data": {"base64": "W10="}}}).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(WifiScanEvent) == WifiScanEvent([])
    await bus.teardown()


def test_native_ota_capabilities() -> None:
    settings = _device_info().capabilities.settings
    assert settings.ota_once is not None
    assert settings.ota_once.execute is ScheduleOtaOnce
    assert settings.ota_start is not None
    assert settings.ota_start.execute is StartOta


async def test_ota_setting_preserves_status() -> None:
    bus = EventBus(AsyncMock(), _device_info().capabilities)
    event = OtaEvent(True, False, "1.75.1", "idle", 0, False, False, 0)
    bus.notify(event)
    GetOta.handle_set_args(bus, {"updateOnce": 1})
    assert bus.get_last_event(OtaEvent) == OtaEvent(
        True, False, "1.75.1", "idle", 0, True, False, 0
    )
    GetOta.handle_set_args(bus, {"autoSwitch": 1})
    assert bus.get_last_event(OtaEvent) == OtaEvent(
        True, True, "1.75.1", "idle", 0, True, False, 0
    )
    await bus.teardown()


def test_native_setup_capabilities() -> None:
    caps = _device_info().capabilities
    assert caps.matter_fabrics is not None
    assert caps.matter_fabrics.get == [GetChipAgentList()]
    assert caps.remove_matter_fabric is not None
    assert caps.remove_matter_fabric.execute is RemoveMatterFabric
    assert caps.clear_matter_fabrics is not None
    assert caps.clear_matter_fabrics.execute is ClearMatterFabrics
    assert caps.matter_pairing_status is not None
    assert caps.matter_pairing_status.execute is GetChipAgentNet
    assert caps.matter_pairing is not None
    assert caps.matter_pairing.execute is SetChipAgentNet
    assert caps.settings.beginner_guide is not None
    assert caps.settings.beginner_guide.get == []
    assert caps.settings.set_beginner_guide is not None
    assert caps.settings.set_beginner_guide.execute is SetBeginnerOnlineGuide
    assert caps.settings.display_stats is not None
    assert caps.settings.display_stats.execute is GetDisplayStats
    assert caps.settings.clear_display_stats is not None
    assert caps.settings.clear_display_stats.execute is ClearDisplayStats


@pytest.mark.parametrize(
    ("name", "data", "event"),
    [
        (
            "onChipAgentList",
            {"data": [{"id": 7, "label": "test"}]},
            MatterFabricEvent([{"id": 7, "label": "test"}]),
        ),
        (
            "onChipAgentNet",
            {
                "startRsp": 0,
                "totalTime": 900,
                "leftTime": 899,
                "pairingCode": "synthetic-pin",
            },
            MatterPairingEvent(0, 900, 899),
        ),
        ("onDisplayStats", {"totalArea": 15}, DisplayStatsEvent({"totalArea": 15})),
        (
            "onBeginnerOnlineGuide",
            {"step": "voice"},
            BeginnerGuideEvent({"step": "voice"}),
        ),
    ],
)
async def test_native_setup_notifications(
    name: str, data: dict[str, Any], event: Event
) -> None:
    await _assert_native_notification(name, data, event)


def test_native_display_and_grid_capabilities() -> None:
    caps = _device_info().capabilities
    assert caps.settings.display_demo is not None
    assert caps.settings.display_demo.execute is Display
    assert caps.map is not None
    assert caps.map.grid is not None
    assert caps.map.grid.execute is GetMapInfo
    assert caps.map.grid_ping is not None
    assert caps.map.grid_ping.execute is MapInfoPing


async def test_grid_fragments_notification() -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onMapInfo", info)
    assert decoder is not None
    for index in (1, 0):
        data = {
            "mid": "42",
            "type": "ol",
            "value": f"fragment-{index}",
            "index": index,
            "totalCount": 2,
        }
        assert (
            decoder.handle(bus, {"body": {"data": data}}).state == HandlingState.SUCCESS
        )
        assert bus.get_last_event(MapGridEvent) == MapGridEvent(data)
    await bus.teardown()


def test_native_diagnostic_capabilities() -> None:
    caps = _device_info().capabilities
    diagnostic = caps.diagnostic
    assert diagnostic is not None
    assert diagnostic.module_detail is not None
    assert diagnostic.module_detail.execute is GetModuleDetail
    assert diagnostic.debug_message is not None
    assert diagnostic.debug_message.execute is GetDebugMsg
    assert diagnostic.service_mode is not None
    assert diagnostic.service_mode.execute is SetFct
    assert diagnostic.diagnostic_heartbeat is not None
    assert diagnostic.diagnostic_heartbeat.execute is DebugHeartbeat
    assert diagnostic.module_check is not None
    assert diagnostic.module_check.execute is StartModuleCheck
    assert caps.get_refresh_commands(ModuleDetailEvent) == []
    assert caps.get_refresh_commands(DebugMessageEvent) == []


@pytest.mark.parametrize(
    ("name", "data", "event"),
    [
        (
            "onModuleDetail",
            {"type": "r_time", "content": "{}"},
            ModuleDetailEvent({"type": "r_time", "content": "{}"}),
        ),
        ("onDebugMsg", {"value": "diagnostic"}, DebugMessageEvent("diagnostic")),
    ],
)
async def test_native_diagnostic_notification(
    name: str, data: dict[str, Any], event: Event
) -> None:
    await _assert_native_notification(name, data, event)


def test_native_error_inventory_capability() -> None:
    caps = _device_info().capabilities
    assert caps.error_codes is not None
    assert caps.error_codes.get == caps.error.get
    assert caps.error_codes.event is ErrorCodesEvent


@pytest.mark.parametrize("wrapped", [True, False])
@pytest.mark.parametrize(
    "initial", [{"enable": 0}, {"enable": 1}, {}, {"enable": 2}, {"enable": "1"}]
)
async def test_detergent_concentration_requires_enabled_dosing(
    wrapped: bool, initial: dict[str, Any]
) -> None:
    setting = _device_info().capabilities.settings.switch_state
    assert setting is not None
    assert setting.detergent_concentration is not None
    assert setting.detergent_concentration.set is SetDetergentConcentration
    allowed = type(initial.get("enable")) is int and initial["enable"] == 1
    calls, bus = await _execute_profile_command(
        setting.detergent_concentration.set(1),
        [initial, {}] if allowed else [initial],
        wrapped=wrapped,
    )
    assert [call["cmdName"] for call in calls] == (
        ["getCfState", "setSwitchState"] if allowed else ["getCfState"]
    )
    if allowed:
        assert calls[-1]["payload"]["body"]["data"] == {"disinfectantConcentration": 1}
    await bus.teardown()


async def test_schedule_live_notification() -> None:
    """Replay the actual R48 direct-list MQTT notification."""
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onSched_V2", info)
    assert decoder is not None
    data = [
        {
            "content": {
                "jsonStr": '{"content":{"entrust":0,"name":"test t90s","type":"qcClean","value":"5948"},"router":"plan"}',
                "name": "clean",
            },
            "enable": 0,
            "hour": 9,
            "index": 0,
            "mapNickName": "",
            "mid": "1874474245",
            "minute": 0,
            "repeat": "0000000",
            "sid": "5744",
            "state": 0,
            "supportBatchDel": 1,
            "trigger": "app",
        }
    ]
    assert decoder.handle(bus, {"body": {"data": data}}).state == HandlingState.SUCCESS
    assert bus.get_last_event(ScheduleEvent) == ScheduleEvent(data)
    await bus.teardown()


async def test_scenario_live_notification() -> None:
    """Replay the actual R48 direct-list MQTT notification."""
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onQuickCommand", info)
    assert decoder is not None
    data = [
        {
            "array": [
                {
                    "content": "1,7,,2,0,30,0,0,0;1,6,,1,0,30,0,0,0",
                    "fromAiRecommend": 0,
                    "icon": "map-customize-selectarea",
                    "mid": "1874474245",
                    "name": "test t90s",
                    "qcid": "5948",
                    "state": 0,
                    "type": 1,
                }
            ],
            "mid": "1874474245",
            "sort": "",
            "supportBatchDel": 1,
        }
    ]
    assert decoder.handle(bus, {"body": {"data": data}}).state == HandlingState.SUCCESS
    assert bus.get_last_event(QuickCommandEvent) == QuickCommandEvent(data)
    await bus.teardown()


async def test_live_stop_projects_idle_when_away() -> None:
    """An observed native stop while away must not leave the robot cleaning."""
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    charge = get_message("onChargeState", info)
    work = get_message("onWorkState", info)
    assert charge is not None
    assert work is not None
    try:
        assert (
            charge.handle(
                bus,
                {
                    "body": {
                        "data": {"chargeRate": 0, "isCharging": 0, "mode": "autoEmpty"}
                    }
                },
            ).state
            == HandlingState.SUCCESS
        )
        assert (
            work.handle(
                bus,
                {
                    "body": {
                        "data": {
                            "paused": 0,
                            "robotState": {
                                "state": "cleaning",
                                "trigger": "app",
                                "cleanState": {
                                    "cid": 3144351787,
                                    "entrust": 0,
                                    "type": "freeClean",
                                },
                            },
                            "stationState": {"state": "idle", "trigger": "app"},
                        }
                    }
                },
            ).state
            == HandlingState.SUCCESS
        )
        assert bus.get_last_event(StateEvent) == StateEvent(State.CLEANING)
        stopped = {
            "paused": 0,
            "robotState": {"state": "idle", "trigger": "app"},
            "stationState": {"state": "idle", "trigger": "app"},
        }
        assert (
            work.handle(bus, {"body": {"data": stopped}}).state == HandlingState.SUCCESS
        )
        assert bus.get_last_event(WorkStateEvent) == WorkStateEvent(stopped)
        assert bus.get_last_event(StationEvent) == StationEvent(StationState.IDLE)
        assert bus.get_last_event(StateEvent) == StateEvent(State.IDLE)
    finally:
        await bus.teardown()


@pytest.mark.parametrize("wrapped", [True, False])
async def test_schedule_notification_replaces_list(wrapped: bool) -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onSched_V2", info)
    assert decoder is not None
    try:
        bus.notify(ScheduleEvent([{"sid": "17"}, {"sid": "18"}]))
        for data in ([{"sid": "19"}], []):
            assert (
                decoder.handle(
                    bus, {"body": {"data": {"data": data} if wrapped else data}}
                ).state
                == HandlingState.SUCCESS
            )
            assert bus.get_last_event(ScheduleEvent) == ScheduleEvent(data)
    finally:
        await bus.teardown()


@pytest.mark.parametrize(
    ("name", "initial", "data"),
    [
        ("onSched_V2", ScheduleEvent([{"sid": "17"}]), {}),
        ("onSched_V2", ScheduleEvent([{"sid": "17"}]), {"data": "invalid"}),
        ("onSched_V2", ScheduleEvent([{"sid": "17"}]), [None]),
        ("onQuickCommand", QuickCommandEvent([{"mid": "42", "array": []}]), {}),
        (
            "onQuickCommand",
            QuickCommandEvent([{"mid": "42", "array": []}]),
            {"data": "invalid"},
        ),
        (
            "onQuickCommand",
            QuickCommandEvent([{"mid": "42", "array": []}]),
            [{"array": []}],
        ),
        (
            "onQuickCommand",
            QuickCommandEvent([{"mid": "42", "array": []}]),
            [{"mid": "42", "array": []}, {"mid": "43", "array": None}],
        ),
        (
            "onQuickCommand",
            QuickCommandEvent([{"mid": "42", "array": []}]),
            [{"mid": "42", "array": [None]}],
        ),
    ],
)
async def test_planning_notification_invalid_preserves_state(
    name: str, initial: Event, data: Any
) -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message(name, info)
    assert decoder is not None
    try:
        bus.notify(initial)
        assert (
            decoder.handle(bus, {"body": {"data": data}}).state
            == HandlingState.ANALYSE_LOGGED
        )
        assert bus.get_last_event(type(initial)) == initial
    finally:
        await bus.teardown()


@pytest.mark.parametrize(
    ("charging", "previous", "paused", "expected"),
    [
        (0, State.CLEANING, 0, State.IDLE),
        (0, State.PAUSED, 0, State.IDLE),
        (0, State.RETURNING, 0, State.IDLE),
        (0, State.CLEANING, 1, State.PAUSED),
        (0, State.DOCKED, 0, State.DOCKED),
        (1, State.DOCKED, 0, State.DOCKED),
        (2, State.DOCKED, 0, State.DOCKED),
        (None, State.CLEANING, 0, State.CLEANING),
    ],
)
async def test_idle_projection_respects_charge_and_pause(
    charging: int | None, previous: State, paused: int, expected: State
) -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    work = get_message("onWorkState", info)
    charge = get_message("onChargeState", info)
    assert work is not None
    assert charge is not None
    try:
        if charging is not None:
            assert (
                charge.handle(bus, {"body": {"data": {"isCharging": charging}}}).state
                == HandlingState.SUCCESS
            )
        bus.notify(StateEvent(previous))
        data = {
            "paused": paused,
            "robotState": {"state": "idle"},
            "stationState": {"state": "idle"},
        }
        assert work.handle(bus, {"body": {"data": data}}).state == HandlingState.SUCCESS
        assert bus.get_last_event(StateEvent) == StateEvent(expected)
        assert bus.get_last_event(StationEvent) == StationEvent(StationState.IDLE)
        assert bus.get_last_event(WorkStateEvent) == WorkStateEvent(data)
        assert bus.get_last_event(ReportStatsEvent) is None
    finally:
        await bus.teardown()


async def test_live_departure_after_late_charging_notification() -> None:
    """Replay the C06 work/charge sequence after a quick restart from dock."""
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    charge = get_message("onChargeState", info)
    work = get_message("onWorkState", info)
    assert charge is not None
    assert work is not None
    try:
        for charging, rate in ((2, 0), (1, 0)):
            assert (
                charge.handle(
                    bus,
                    {
                        "body": {
                            "data": {
                                "chargeRate": rate,
                                "isCharging": charging,
                                "mode": "autoEmpty",
                            }
                        }
                    },
                ).state
                == HandlingState.SUCCESS
            )
        assert (
            work.handle(
                bus,
                {
                    "body": {
                        "data": {
                            "paused": 0,
                            "robotState": {"state": "idle", "trigger": "app"},
                            "stationState": {"state": "idle", "trigger": "app"},
                        }
                    }
                },
            ).state
            == HandlingState.SUCCESS
        )
        active = {
            "paused": 0,
            "robotState": {
                "state": "cleaning",
                "trigger": "app",
                "cleanState": {"cid": 3836149813, "entrust": 0, "type": "freeClean"},
            },
            "stationState": {"state": "idle", "trigger": "app"},
        }
        assert (
            work.handle(bus, {"body": {"data": active}}).state == HandlingState.SUCCESS
        )
        assert bus.get_last_event(StateEvent) == StateEvent(State.CLEANING)
        for charging, rate in ((1, 6), (1, 6), (0, 6), (0, 0)):
            assert (
                charge.handle(
                    bus,
                    {
                        "body": {
                            "data": {
                                "chargeRate": rate,
                                "isCharging": charging,
                                "mode": "autoEmpty",
                            }
                        }
                    },
                ).state
                == HandlingState.SUCCESS
            )
        assert bus.get_last_event(WorkStateEvent) == WorkStateEvent(active)
        assert bus.get_last_event(StateEvent) == StateEvent(State.CLEANING)
    finally:
        await bus.teardown()


@pytest.mark.parametrize(
    ("robot", "station", "paused", "expected"),
    [
        ("cleaning", "idle", 0, State.CLEANING),
        ("cleaning", "idle", 1, State.PAUSED),
        ("cleaning", "washing", 0, State.DOCKED),
        ("cleaning", "spinDrying", 0, State.DOCKED),
        ("cleaning", "drying", 0, State.DOCKED),
        ("idle", "idle", 0, State.DOCKED),
        ("idle", "goCharging", 0, State.DOCKED),
    ],
)
async def test_departure_projection_respects_native_work(
    robot: str, station: str, paused: int, expected: State
) -> None:
    info = _device_info()
    bus = EventBus(AsyncMock(), info.capabilities)
    charge = get_message("onChargeState", info)
    work = get_message("onWorkState", info)
    assert charge is not None
    assert work is not None
    try:
        data = {
            "paused": paused,
            "robotState": {"state": robot},
            "stationState": {"state": station},
        }
        assert work.handle(bus, {"body": {"data": data}}).state == HandlingState.SUCCESS
        assert (
            charge.handle(bus, {"body": {"data": {"isCharging": 1}}}).state
            == HandlingState.SUCCESS
        )
        assert bus.get_last_event(StateEvent) == StateEvent(State.DOCKED)
        assert (
            charge.handle(bus, {"body": {"data": {"isCharging": 0}}}).state
            == HandlingState.SUCCESS
        )
        assert bus.get_last_event(StateEvent) == StateEvent(expected)
        assert bus.get_last_event(WorkStateEvent) == WorkStateEvent(data)
    finally:
        await bus.teardown()
