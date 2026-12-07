"""Charge commands."""

from __future__ import annotations

from enum import IntEnum
from typing import TYPE_CHECKING, Any

from deebot_client.events.station import (
    ChargeStateEvent,
    StationInfoEvent,
    WorkStateEvent,
)
from deebot_client.message import HandlingResult, HandlingState

from .charge_state import GetChargeState
from .common import ExecuteCommand, JsonGetCommand
from .water_info import GetWaterInfo
from .work_state import GetWorkState

if TYPE_CHECKING:
    from deebot_client import commands
    from deebot_client.authentication import Authenticator
    from deebot_client.event_bus import EventBus
    from deebot_client.models import ApiDeviceInfo


class StationControl(IntEnum):
    """Native station operation control."""

    START = 1
    PAUSE = 2
    RESUME = 3
    STOP = 4


class StationAction(ExecuteCommand):
    """Station Action command."""

    NAME = "stationAction"

    def __init__(
        self,
        action: commands.StationAction,
        control: StationControl = StationControl.START,
    ) -> None:
        super().__init__({"act": control.value, "type": action.value})


class StationActionStart(StationAction):
    """Start an available station operation with its native prerequisites."""

    def __init__(self, action: commands.StationAction) -> None:
        super().__init__(action)
        self._operation = action.value

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        read = await GetWorkState().execute(authenticator, device_info, event_bus)
        work = event_bus.get_last_event(WorkStateEvent)
        if (
            not read.device_reached
            or work is None
            or read.raw_response.get("resp", {}).get("body", {}).get("data")
            != work.data
            or self._operation not in (1, 2, 4)
            or work.station.get("state") not in ("idle", "goCharging")
        ):
            return HandlingResult(HandlingState.FAILED), read.raw_response
        if not await self._prerequisites(work, authenticator, device_info, event_bus):
            return HandlingResult(HandlingState.FAILED), {}
        if event_bus.get_last_event(WorkStateEvent) != work:
            return HandlingResult(HandlingState.FAILED), {}
        return await super()._execute(authenticator, device_info, event_bus)

    async def _prerequisites(
        self,
        work: WorkStateEvent,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> bool:
        if self._operation in (2, 4):
            read = await GetWaterInfo().execute(authenticator, device_info, event_bus)
            data = read.raw_response.get("resp", {}).get("body", {}).get("data", {})
            if (
                not read.device_reached
                or not isinstance(data, dict)
                or type(data.get("enable")) is not int
                or data["enable"] != 1
            ):
                return False
        if self._operation == 2 or work.robot.get("state") in ("video", "mapping"):
            read = await GetChargeState().execute(authenticator, device_info, event_bus)
            data = read.raw_response.get("resp", {}).get("body", {}).get("data", {})
            return (
                read.device_reached
                and isinstance(data, dict)
                and type(data.get("isCharging")) is int
                and data["isCharging"] in (1, 2)
            )
        return True


class StationActionControl(StationAction):
    """Control the native operation rather than starting an unrelated service."""

    def __init__(self, action: commands.StationAction, control: StationControl) -> None:
        super().__init__(action, control)
        self._operation = action.value
        self._control = control

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        read = await GetWorkState().execute(authenticator, device_info, event_bus)
        work = event_bus.get_last_event(WorkStateEvent)
        if (
            not read.device_reached
            or work is None
            or read.raw_response.get("resp", {}).get("body", {}).get("data")
            != work.data
            or not self._allowed(work)
        ):
            return HandlingResult(HandlingState.FAILED), read.raw_response
        return await super()._execute(authenticator, device_info, event_bus)

    def _allowed(self, work: WorkStateEvent) -> bool:
        phase = work.station.get("state")
        phases = {
            1: ("goEmptying", "emptying"),
            2: ("goDrying", "drying"),
            4: ("goWashing", "washing", "spinDrying"),
            3: ("goSelfCleaning", "selfCleaning"),
            9: ("cooling",),
            10: ("reCharging",),
            11: ("goSuperCharging",),
            12: ("deebotSelfClean",),
        }
        if self._control == StationControl.START or phase not in phases.get(
            self._operation, ()
        ):
            return False
        if phase in ("emptying", "spinDrying"):
            return False
        if self._control == StationControl.PAUSE:
            return not work.paused and (
                self._operation in (4, 9, 11, 12) or phase in ("goEmptying", "goDrying")
            )
        if self._control == StationControl.RESUME:
            return work.paused
        return self._control == StationControl.STOP


class GetStationInfo(JsonGetCommand):
    """Read the native station descriptor."""

    NAME = "getStationInfo"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(StationInfoEvent(data))
        return HandlingResult.success()


def _is_idle(work: WorkStateEvent) -> bool:
    return work.robot.get("state") == "idle" and work.station.get("state") in (
        "idle",
        "drying",
        "deebotSelfClean",
    )


class StationMaintenance(StationAction):
    """Maintenance starts with the native prerequisites for each operation."""

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        read = await GetWorkState().execute(authenticator, device_info, event_bus)
        work = event_bus.get_last_event(WorkStateEvent)
        if (
            not read.device_reached
            or work is None
            or read.raw_response.get("resp", {}).get("body", {}).get("data")
            != work.data
        ):
            return HandlingResult(HandlingState.FAILED), read.raw_response
        if not isinstance(self._args, dict) or self._args.get("act") != 1:
            return HandlingResult(HandlingState.FAILED), {}
        operation = self._args["type"]
        if (
            operation not in (6, 8, 12)
            or (operation == 6 and not _is_idle(work))
            or (
                operation == 12
                and (work.robot.get("state"), work.station.get("state"))
                != ("idle", "idle")
            )
        ):
            return HandlingResult(HandlingState.FAILED), {}
        read = await GetChargeState().execute(authenticator, device_info, event_bus)
        data = read.raw_response.get("resp", {}).get("body", {}).get("data", {})
        charge = event_bus.get_last_event(ChargeStateEvent)
        if (
            not read.device_reached
            or not isinstance(data, dict)
            or charge is None
            or type(data.get("isCharging")) is not int
            or data["isCharging"] != charge.is_charging
            or charge.is_charging not in (1, 2)
        ):
            return HandlingResult(HandlingState.FAILED), read.raw_response
        if operation == 6:
            info = await GetStationInfo().execute(authenticator, device_info, event_bus)
            descriptor = (
                info.raw_response.get("resp", {}).get("body", {}).get("data", {})
            )
            supported = (
                info.device_reached
                and isinstance(descriptor, dict)
                and descriptor.get("boilerDrain") == 1
            )
        else:
            supported = True
        if (
            not supported
            or event_bus.get_last_event(WorkStateEvent) != work
            or event_bus.get_last_event(ChargeStateEvent) != charge
        ):
            return HandlingResult(HandlingState.FAILED), {}
        return await super()._execute(authenticator, device_info, event_bus)


class EmptyRobotWaterTank(ExecuteCommand):
    """Empty the robot water tank."""

    NAME = "waterTankEmpty"

    def __init__(self) -> None:
        super().__init__({"act": "start"})

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        read = await GetWorkState().execute(authenticator, device_info, event_bus)
        work = event_bus.get_last_event(WorkStateEvent)
        if (
            not read.device_reached
            or work is None
            or read.raw_response.get("resp", {}).get("body", {}).get("data")
            != work.data
            or not _is_idle(work)
        ):
            return HandlingResult(HandlingState.FAILED), read.raw_response
        return await super()._execute(authenticator, device_info, event_bus)
