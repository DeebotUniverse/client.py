"""DEEBOT T90S PRO OMNI Capabilities."""

from __future__ import annotations

from functools import partial
from types import MappingProxyType
from typing import TYPE_CHECKING

from deebot_client.capabilities import (
    Capabilities,
    CapabilityClean,
    CapabilityCleanAction,
    CapabilityCustomCommand,
    CapabilityDiagnostic,
    CapabilityEvent,
    CapabilityExecute,
    CapabilityExecuteTypes,
    CapabilityLifeSpan,
    CapabilityMap,
    CapabilityNumber,
    CapabilitySet,
    CapabilitySetEnable,
    CapabilitySettings,
    CapabilitySetTypes,
    CapabilityStation,
    CapabilityStats,
    CapabilitySwitchSettings,
    CapabilityWashSettings,
    CapabilityWater,
    DeviceType,
)
from deebot_client.commands import StationAction
from deebot_client.commands.json import station_action
from deebot_client.commands.json.ai_clean_items import (
    GetAICleanItems,
    SetParticulateCleaning,
)
from deebot_client.commands.json.auto_add_cleaner import (
    GetAutoAddCleaner,
    SetAutoAddCleaner,
)
from deebot_client.commands.json.auto_empty import (
    GetAutoEmpty,
    SetAutoEmptyIntensity,
    SetAutoEmptyWithIntensity,
)
from deebot_client.commands.json.battery import GetBattery
from deebot_client.commands.json.beginner_guide import SetBeginnerOnlineGuide
from deebot_client.commands.json.block import GetBlock, SetBlock
from deebot_client.commands.json.charge import Charge
from deebot_client.commands.json.charge_state import GetChargeState
from deebot_client.commands.json.charge_time import GetChargeTime, SetChargeTime
from deebot_client.commands.json.child_lock import GetChildLock, SetChildLock
from deebot_client.commands.json.clean import (
    CleanAreaFreeV2,
    CleanV2ActOnly,
    GetCleanInfoV2,
)
from deebot_client.commands.json.clean_count import (
    GetCleanCount,
    SetCleanCountOnceOrTwice,
)
from deebot_client.commands.json.clean_logs import GetCleanLogs, GetCleanRecord
from deebot_client.commands.json.clean_task_queue import (
    AdjustCleanTask,
    DeleteCleanTask,
    GetCleanTaskQueue,
    InsertCleanTasks,
)
from deebot_client.commands.json.clear_map import ClearBuildingMap
from deebot_client.commands.json.continuous_cleaning import GetBreakPointStatus
from deebot_client.commands.json.custom import CustomCommand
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
from deebot_client.commands.json.drying_duration import (
    GetDryingDuration,
    SetDryingDuration,
)
from deebot_client.commands.json.efficiency import GetCustomAreaMode, SetCustomAreaMode
from deebot_client.commands.json.error import CloseReminders, GetError, GetReminder
from deebot_client.commands.json.fan_speed import GetFanSpeed, SetFanSpeed
from deebot_client.commands.json.fill_light import GetFillLight, SetWorkLight
from deebot_client.commands.json.life_span import GetLifeSpan, ResetJsonLifeSpan
from deebot_client.commands.json.map import (
    GetCachedMapInfo,
    GetMapInfo,
    GetMapInfoV2,
    GetMapSetV2Paged,
    GetMapTraceLargePage,
    GetWifiSignalGrid,
    MapInfoPing,
)
from deebot_client.commands.json.map.ai_map import GetAIMapV2
from deebot_client.commands.json.map.building import QuickBuilding, ReBuilding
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
    SetCachedMultiMapState,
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
    WASH_INTERVALS,
    GetMopAutoWashFrequency,
    SetMopAutoWashInterval,
    SetNativeWashInfo,
    SetWashInfo,
    WashSetting,
)
from deebot_client.commands.json.mop_expand import GetMopExpand, SetMopExpand
from deebot_client.commands.json.move import Move
from deebot_client.commands.json.network import (
    AddWifiNetwork,
    DeleteWifiNetwork,
    GetDeviceInfo,
    GetNetInfo,
    GetWifiList,
    GetWifiScanList,
)
from deebot_client.commands.json.ota import GetOta, ScheduleOtaOnce, SetOta, StartOta
from deebot_client.commands.json.play_sound import PlaySound
from deebot_client.commands.json.pos import GetMopPos, GetPosV2
from deebot_client.commands.json.quick_command import (
    CleanQuickCommand,
    DeleteQuickCommand,
    GetQuickCommand,
    QuickCommandDefinition,
    SaveQuickCommand,
    SortQuickCommands,
)
from deebot_client.commands.json.schedule import (
    DeleteSchedule,
    GetNextSchedule,
    GetSchedule,
    SaveSchedule,
    SetScheduleEnabled,
    SkipScheduleOnce,
)
from deebot_client.commands.json.sleep import GetSleep
from deebot_client.commands.json.stats import (
    GetStats,
    GetTotalStats,
    GetWorkProgressReport,
)
from deebot_client.commands.json.super_charge import GetSuperCharge, SetSuperCharge
from deebot_client.commands.json.switch_state import (
    GetSwitchState,
    SetDetergentConcentration,
    SetSwitchState,
    SwitchFunction,
)
from deebot_client.commands.json.time_zone import GetTimeZone, SetTimeZone
from deebot_client.commands.json.true_detect import (
    GetTrueDetect,
    SetTrueDetectWithLevel,
)
from deebot_client.commands.json.video import (
    GetAudioCallState,
    GetLiveLaunchPwdState,
    SetAudioCallState,
)
from deebot_client.commands.json.voice import GetVoiceV2, SetVoiceV2
from deebot_client.commands.json.voice_assistant_state import (
    GetVoiceAssistantState,
    SetVoiceAssistantState,
    SetVoiceLifeReminder,
    SetVoiceWakeupWord,
)
from deebot_client.commands.json.volume import GetVolume, SetVolumeWithTotal
from deebot_client.commands.json.water_info import GetWaterInfo, SetWaterInfo
from deebot_client.commands.json.work_mode import GetWorkMode, SetWorkMode
from deebot_client.commands.json.work_state import GetWorkState
from deebot_client.const import DataType
from deebot_client.events import (
    AICleanItemsEvent,
    AudioCallEvent,
    AutoAddCleanerEvent,
    AvailabilityEvent,
    BatteryEvent,
    BeginnerGuideEvent,
    BreakPointStatusEvent,
    CachedMapInfoEvent,
    CarpetAutoFanBoostEvent,
    ChargeTimeEvent,
    ChildLockEvent,
    CleanCountEvent,
    CleanInfoEvent,
    CleanLogEvent,
    CleanRecordEvent,
    CleanTaskQueueEvent,
    ContinuousCleaningEvent,
    CustomCommandEvent,
    ErrorCodesEvent,
    ErrorEvent,
    FanSpeedEvent,
    FanSpeedLevel,
    FillLightEvent,
    JsonLifeSpan,
    LifeSpan,
    LifeSpanEvent,
    LiveLaunchPwdStateEvent,
    MapChangedEvent,
    MapTraceEvent,
    MatterFabricEvent,
    MopExpandEvent,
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
    ScheduleEvent,
    SleepEvent,
    StateEvent,
    StationEvent,
    StatsEvent,
    SuperChargeEvent,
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
    water_info,
)
from deebot_client.events.auto_empty import AutoEmptyDetailsEvent, AutoEmptyEvent
from deebot_client.events.efficiency_mode import CustomAreaMode, CustomAreaModeEvent
from deebot_client.events.map import (
    AIMapEvent,
    CachedMapDetailsEvent,
    MopPositionEvent,
    RobotMapStateEvent,
)
from deebot_client.events.mop_auto_wash_frequency import (
    MopAutoWashFrequencyEvent,
    WashInfoEvent,
)
from deebot_client.events.network import (
    FirmwareDetailsEvent,
    WifiListEvent,
)
from deebot_client.events.station import (
    ChargeStateEvent,
    DryingDurationEvent,
    StationInfoEvent,
    WorkStateEvent,
)
from deebot_client.events.switch_state import SwitchStateEvent
from deebot_client.models import StaticDeviceInfo

if TYPE_CHECKING:
    from deebot_client.command import Command


def get_device_info() -> StaticDeviceInfo:
    """Get device info for this model."""
    switch_state_get: list[Command] = [GetSwitchState(tuple(SwitchFunction))]
    wash_info_get: list[Command] = [GetMopAutoWashFrequency()]
    # Observed in the 298z64 getLifeSpan response (2026-12-01).
    # Request strainer only when the optional AWD module is enabled.
    # No model-specific AWD status contract is established.
    life_span_types: tuple[LifeSpan | JsonLifeSpan, ...] = (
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
    return StaticDeviceInfo(
        DataType.JSON,
        Capabilities(
            device_type=DeviceType.VACUUM,
            availability=CapabilityEvent(
                AvailabilityEvent, [GetBattery(is_available_check=True)]
            ),
            battery=CapabilityEvent(BatteryEvent, [GetBattery()]),
            charge=CapabilityExecute(Charge),
            clean=CapabilityClean(
                action=CapabilityCleanAction(
                    command=CleanV2ActOnly,
                    area=CleanAreaFreeV2,
                    area_uses_global_count=True,
                ),
                continuous=CapabilitySetEnable(
                    ContinuousCleaningEvent,
                    [GetSwitchState((SwitchFunction.CONTINUOUS_CLEANING,))],
                    partial(SetSwitchState, SwitchFunction.CONTINUOUS_CLEANING),
                ),
                count=CapabilityNumber(
                    event=CleanCountEvent,
                    get=[GetCleanCount()],
                    set=SetCleanCountOnceOrTwice,
                    min=1,
                    max=2,
                ),
                log=CapabilityEvent(CleanLogEvent, [GetCleanLogs()]),
                local_records=CapabilityEvent(CleanRecordEvent, [GetCleanRecord()]),
                quick_commands=CapabilityEvent(QuickCommandEvent, [GetQuickCommand()]),
                save_quick_command=CapabilityExecute(SaveQuickCommand),
                room_scenario=QuickCommandDefinition.from_rooms,
                delete_quick_command=CapabilityExecute(DeleteQuickCommand),
                sort_quick_commands=CapabilityExecute(SortQuickCommands),
                start_quick_command=CapabilityExecute(CleanQuickCommand),
                task_queue=CapabilityEvent(CleanTaskQueueEvent, [GetCleanTaskQueue()]),
                info=CapabilityEvent(CleanInfoEvent, [GetCleanInfoV2()]),
                breakpoint_status=CapabilityEvent(
                    BreakPointStatusEvent, [GetBreakPointStatus()]
                ),
                insert_tasks=CapabilityExecute(InsertCleanTasks),
                delete_task=CapabilityExecute(DeleteCleanTask),
                adjust_task=CapabilityExecute(AdjustCleanTask),
                schedules=CapabilityEvent(ScheduleEvent, [GetSchedule()]),
                next_schedule=CapabilityEvent(NextScheduleEvent, [GetNextSchedule()]),
                save_schedule=CapabilityExecute(SaveSchedule),
                enable_schedule=CapabilityExecute(SetScheduleEnabled),
                skip_schedule_once=CapabilityExecute(SkipScheduleOnce),
                delete_schedule=CapabilityExecute(DeleteSchedule),
                work_mode=CapabilitySetTypes(
                    event=WorkModeEvent,
                    get=[GetWorkMode()],
                    set=SetWorkMode,
                    types=(
                        WorkMode.MOP_AFTER_VACUUM,
                        WorkMode.VACUUM,
                        WorkMode.VACUUM_AND_MOP,
                    ),
                ),
            ),
            custom=CapabilityCustomCommand(
                event=CustomCommandEvent, get=[], set=CustomCommand
            ),
            error=CapabilityEvent(ErrorEvent, [GetError()]),
            error_codes=CapabilityEvent(ErrorCodesEvent, [GetError()]),
            reminder=CapabilityEvent(ReminderEvent, [GetReminder()]),
            close_reminders=CapabilityExecute(CloseReminders),
            diagnostic=CapabilityDiagnostic(
                module_detail=CapabilityExecute(GetModuleDetail),
                debug_message=CapabilityExecute(GetDebugMsg),
                service_mode=CapabilityExecute(SetFct),
                diagnostic_heartbeat=CapabilityExecute(DebugHeartbeat),
                module_check=CapabilityExecute(StartModuleCheck),
            ),
            sleep=CapabilityEvent(SleepEvent, [GetSleep()]),
            move=CapabilityExecute(Move),
            audio_call=CapabilitySet(
                AudioCallEvent, [GetAudioCallState()], SetAudioCallState
            ),
            video_access=CapabilityEvent(
                LiveLaunchPwdStateEvent, [GetLiveLaunchPwdState()]
            ),
            fan_speed=CapabilitySetTypes(
                event=FanSpeedEvent,
                get=[GetFanSpeed()],
                set=SetFanSpeed,
                types=(
                    FanSpeedLevel.QUIET,
                    FanSpeedLevel.NORMAL,
                    FanSpeedLevel.MAX,
                    FanSpeedLevel.MAX_PLUS,
                ),
            ),
            life_span=CapabilityLifeSpan[LifeSpan | JsonLifeSpan](
                types=life_span_types,
                event=LifeSpanEvent,
                get=[GetLifeSpan(life_span_types)],
                reset=ResetJsonLifeSpan,
            ),
            map=CapabilityMap(
                cached_info=CapabilityEvent(CachedMapInfoEvent, [GetCachedMapInfo()]),
                changed=CapabilityEvent(MapChangedEvent, []),
                info=CapabilityExecute(GetMapInfoV2),
                grid=CapabilityExecute(GetMapInfo),
                wifi_signal_grid=CapabilityExecute(GetWifiSignalGrid),
                grid_ping=CapabilityExecute(MapInfoPing),
                position=CapabilityEvent(PositionsEvent, [GetPosV2()]),
                rooms=CapabilityEvent(RoomsEvent, [GetCachedMapInfo()]),
                set=CapabilityExecute(GetMapSetV2Paged),
                trace=CapabilityEvent(MapTraceEvent, [GetMapTraceLargePage()]),
                rename_room=CapabilityExecute(RenameRoom),
                merge_rooms=CapabilityExecute(MergeRooms),
                divide_room=CapabilityExecute(DivideRoom),
                set_restricted_zone=CapabilityExecute(SetRestrictedZone),
                delete_restricted_zone=CapabilityExecute(DeleteRestrictedZone),
                features=CapabilityExecute(GetMapSetV2Paged),
                cached_details=CapabilityEvent(
                    CachedMapDetailsEvent, [GetCachedMapInfo()]
                ),
                multi_state=CapabilitySetEnable(
                    MultimapStateEvent, [GetCachedMapInfo()], SetCachedMultiMapState
                ),
                disable_multi_state=CapabilityExecute(
                    partial(SetCachedMultiMapState, False)
                ),
                rename=CapabilityExecute(RenameMap),
                rotate=CapabilityExecute(RotateMap),
                select=CapabilityExecute(SelectMap),
                backup=CapabilityExecute(BackupMap),
                restore=CapabilityExecute(RestoreMap),
                replace=CapabilityExecute(ReplaceMap),
                resolve_expansion=CapabilityExecute(ResolveMapExpansion),
                save=CapabilityExecute(SaveMap),
                delete=CapabilityExecute(DeleteMap),
                set_structural_feature=CapabilityExecute(SetStructuralFeature),
                delete_structural_feature=CapabilityExecute(DeleteStructuralFeature),
                set_outline=CapabilityExecute(SetMapOutline),
                remove_room=CapabilityExecute(RemoveRoom),
                quick_building=CapabilityExecute(QuickBuilding),
                rebuild=CapabilityExecute(ReBuilding),
                clear_building_map=CapabilityExecute(ClearBuildingMap),
                realtime_areas=CapabilityExecute(GetRealtimeAreas),
                patrol_points=CapabilityExecute(GetMapPoint),
                robot_state=CapabilityEvent(RobotMapStateEvent, [GetRobotState()]),
                ai_map=CapabilityEvent(AIMapEvent, [GetAIMapV2()]),
                mop_position=CapabilityEvent(MopPositionEvent, [GetMopPos()]),
                add_patrol_points=CapabilityExecute(AddMapPoints),
                modify_patrol_points=CapabilityExecute(ModifyMapPoints),
                delete_patrol_points=CapabilityExecute(DeleteMapPoints),
                go_to_point=CapabilityExecute(GoToMapPoint),
                room_sequence=CapabilityExecute(SetRoomSequence),
                room_material=CapabilityExecute(SetRoomMaterial),
                pet_areas=CapabilityExecute(SetPetAreas),
                set_carpet=CapabilityExecute(SetCarpet),
                add_full_carpet=CapabilityExecute(AddFullCarpet),
                set_full_carpet=CapabilityExecute(SetFullCarpet),
                delete_carpet=CapabilityExecute(DeleteCarpet),
                furniture=CapabilityExecute(GetFurnitureInfoV2),
                set_furniture=CapabilityExecute(SetFurniture),
                delete_furniture=CapabilityExecute(DeleteFurniture),
            ),
            network=CapabilityEvent(NetworkInfoEvent, [GetNetInfo()]),
            firmware_details=CapabilityEvent(FirmwareDetailsEvent, [GetDeviceInfo()]),
            saved_wifi=CapabilityEvent(WifiListEvent, [GetWifiList()]),
            wifi_scan=CapabilityExecute(GetWifiScanList),
            add_wifi=CapabilityExecute(AddWifiNetwork),
            delete_wifi=CapabilityExecute(DeleteWifiNetwork),
            matter_fabrics=CapabilityEvent(MatterFabricEvent, [GetChipAgentList()]),
            remove_matter_fabric=CapabilityExecute(RemoveMatterFabric),
            clear_matter_fabrics=CapabilityExecute(ClearMatterFabrics),
            matter_pairing_status=CapabilityExecute(GetChipAgentNet),
            matter_pairing=CapabilityExecute(SetChipAgentNet),
            play_sound=CapabilityExecute(PlaySound),
            settings=CapabilitySettings(
                custom_area_mode=CapabilitySetTypes(
                    event=CustomAreaModeEvent,
                    get=[GetCustomAreaMode()],
                    set=SetCustomAreaMode,
                    types=tuple(CustomAreaMode),
                ),
                voice_life_reminder=CapabilityExecute(SetVoiceLifeReminder),
                voice_wakeup_word=CapabilityExecute(SetVoiceWakeupWord),
                voice_package=CapabilitySet(
                    VoicePackageEvent, [GetVoiceV2()], SetVoiceV2
                ),
                ir_remote_demo=CapabilityExecute(StartIRRemoteDemo),
                display_demo=CapabilityExecute(Display),
                display_stats=CapabilityExecute(GetDisplayStats),
                clear_display_stats=CapabilityExecute(ClearDisplayStats),
                beginner_guide=CapabilityEvent(BeginnerGuideEvent, []),
                set_beginner_guide=CapabilityExecute(SetBeginnerOnlineGuide),
                quiet_hours=CapabilitySet(QuietHoursEvent, [GetBlock()], SetBlock),
                time_zone=CapabilitySet(TimeZoneEvent, [GetTimeZone()], SetTimeZone),
                carpet_auto_fan_boost=CapabilitySetEnable(
                    CarpetAutoFanBoostEvent,
                    [GetSwitchState((SwitchFunction.CARPET_AUTO_FAN_BOOST,))],
                    partial(SetSwitchState, SwitchFunction.CARPET_AUTO_FAN_BOOST),
                ),
                mop_expand=CapabilitySetTypes(
                    event=MopExpandEvent,
                    get=[GetMopExpand()],
                    set=SetMopExpand,
                    types=(0, 1),
                ),
                mop_expand_forced=True,
                particulate_cleaning=CapabilitySet(
                    AICleanItemsEvent, [GetAICleanItems()], SetParticulateCleaning
                ),
                work_light=CapabilitySet(
                    FillLightEvent, [GetFillLight()], SetWorkLight
                ),
                switch_state=CapabilitySwitchSettings(
                    state=CapabilityEvent(SwitchStateEvent, switch_state_get),
                    carpet_strategy=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.CARPET_STRATEGY),
                        types=(0, 1, 2, 3),
                    ),
                    carpet_first=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.CARPET_FIRST),
                        types=(0, 1),
                    ),
                    carpet_fine=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.CARPET_FINE),
                        types=(0, 1),
                    ),
                    carpet_tassel=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.CARPET_TASSEL),
                        types=(0, 1),
                    ),
                    floor_direction=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.FLOOR_DIRECTION),
                        types=(0, 1),
                    ),
                    auto_mop=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.AUTO_MOP),
                        types=(0, 1),
                    ),
                    stain_detection=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.STAIN_DETECTION),
                        types=(0, 1),
                    ),
                    pet_presence=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.PET_PRESENCE),
                        types=(0, 1),
                    ),
                    pet_obstruction=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.PET_OBSTRUCTION),
                        types=(0, 1),
                    ),
                    entrust_clean=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.ENTRUST_CLEAN),
                        types=(0, 1),
                    ),
                    agent_clean=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.AGENT_CLEAN),
                        types=(0, 1),
                    ),
                    dust_box_drying=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.DUST_BOX_DRYING),
                        types=(0, 1),
                    ),
                    detergent_concentration=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=SetDetergentConcentration,
                        types=(0, 1),
                    ),
                    yiko_speak_mode=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.YIKO_SPEAK_MODE),
                        types=(0, 1),
                    ),
                    yiko_robo_gpt=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(SetSwitchState, SwitchFunction.YIKO_ROBO_GPT),
                        types=(0, 1),
                    ),
                    ultrasonic_recognition=CapabilitySetTypes(
                        event=SwitchStateEvent,
                        get=switch_state_get,
                        set=partial(
                            SetSwitchState, SwitchFunction.ULTRASONIC_RECOGNITION
                        ),
                        types=(0, 1),
                    ),
                ),
                mop_auto_wash_frequency=CapabilitySetTypes(
                    event=MopAutoWashFrequencyEvent,
                    get=wash_info_get,
                    set=SetMopAutoWashInterval,
                    types=WASH_INTERVALS,
                ),
                volume=CapabilitySet(VolumeEvent, [GetVolume()], SetVolumeWithTotal),
                true_detect=CapabilitySetEnable(
                    TrueDetectEvent, [GetTrueDetect()], SetTrueDetectWithLevel
                ),
                child_lock=CapabilitySetEnable(
                    ChildLockEvent, [GetChildLock()], SetChildLock
                ),
                ota=CapabilitySetEnable(OtaEvent, [GetOta()], SetOta),
                ota_once=CapabilityExecute(ScheduleOtaOnce),
                ota_start=CapabilityExecute(StartOta),
                voice_assistant=CapabilitySetEnable(
                    VoiceAssistantStateEvent,
                    [GetVoiceAssistantState()],
                    SetVoiceAssistantState,
                ),
            ),
            state=CapabilityEvent(StateEvent, [GetChargeState(), GetWorkState()]),
            station=CapabilityStation(
                action=CapabilityExecuteTypes(
                    station_action.StationActionStart,
                    types=(
                        StationAction.EMPTY_DUSTBIN,
                        StationAction.DRY_MOP,
                        StationAction.WASH_MOP,
                    ),
                ),
                auto_empty=CapabilitySetTypes(
                    event=AutoEmptyEvent,
                    get=[GetAutoEmpty()],
                    set=SetAutoEmptyWithIntensity,
                    types=(
                        auto_empty.Frequency.AUTO,
                        auto_empty.Frequency.SMART,
                    ),
                ),
                auto_empty_details=CapabilitySetTypes(
                    event=AutoEmptyDetailsEvent,
                    get=[GetAutoEmpty()],
                    set=SetAutoEmptyIntensity,
                    types=(0, 1),
                ),
                state=CapabilityEvent(StationEvent, [GetWorkState()]),
                work_state=CapabilityEvent(WorkStateEvent, [GetWorkState()]),
                wash_info=CapabilityWashSettings(
                    state=CapabilityEvent(WashInfoEvent, wash_info_get),
                    mode=CapabilitySetTypes(
                        event=WashInfoEvent,
                        get=wash_info_get,
                        set=partial(SetWashInfo, WashSetting.MODE),
                        types=(0, 1, 2, 3),
                    ),
                    frequency_mode=CapabilitySetTypes(
                        event=WashInfoEvent,
                        get=wash_info_get,
                        set=partial(SetWashInfo, WashSetting.FREQUENCY_MODE),
                        types=(0, 1, 2),
                    ),
                    dry_mop=CapabilitySetTypes(
                        event=WashInfoEvent,
                        get=wash_info_get,
                        set=partial(SetWashInfo, WashSetting.DRY_MOP),
                        types=(0, 1),
                    ),
                ),
                super_charge=CapabilitySetTypes(
                    event=SuperChargeEvent,
                    get=[GetSuperCharge()],
                    set=SetSuperCharge,
                    types=(0, 1),
                ),
                super_charge_forced=True,
                charge_time=CapabilitySet(
                    ChargeTimeEvent, [GetChargeTime()], SetChargeTime
                ),
                auto_add_cleaner=CapabilitySetEnable(
                    AutoAddCleanerEvent, [GetAutoAddCleaner()], SetAutoAddCleaner
                ),
                drying_duration=CapabilitySetTypes(
                    event=DryingDurationEvent,
                    get=[GetDryingDuration()],
                    set=SetDryingDuration,
                    types=(120, 180, 240),
                ),
                control=CapabilityExecute(station_action.StationActionControl),
                maintenance=CapabilityExecuteTypes(
                    station_action.StationMaintenance,
                    types=(
                        StationAction.DRAIN_BOILER,
                        StationAction.DRAINAGE,
                        StationAction.ROBOT_SELF_CLEAN,
                    ),
                ),
                info=CapabilityEvent(
                    StationInfoEvent, [station_action.GetStationInfo()]
                ),
                charge_state=CapabilityEvent(ChargeStateEvent, [GetChargeState()]),
                empty_robot_water_tank=CapabilityExecute(
                    station_action.EmptyRobotWaterTank
                ),
            ),
            stats=CapabilityStats(
                clean=CapabilityEvent(StatsEvent, [GetStats()]),
                report=CapabilityEvent(ReportStatsEvent, []),
                total=CapabilityEvent(TotalStatsEvent, [GetTotalStats()]),
                progress=CapabilityEvent(WorkProgressEvent, [GetWorkProgressReport()]),
            ),
            water=CapabilityWater(
                amount=CapabilityNumber(
                    event=water_info.WaterCustomAmountEvent,
                    get=[GetWaterInfo()],
                    set=lambda custom_amount: SetWaterInfo(custom_amount=custom_amount),
                    min=1,
                    max=50,
                ),
                mop_attached=CapabilityEvent(
                    water_info.MopAttachedEvent, [GetWaterInfo()]
                ),
            ),
        ),
        mqtt_p2p_overrides=MappingProxyType(
            {
                SetAutoEmptyWithIntensity.NAME: SetAutoEmptyWithIntensity,
                SetNativeWashInfo.NAME: SetNativeWashInfo,
                ResetJsonLifeSpan.NAME: ResetJsonLifeSpan,
            }
        ),
    )
