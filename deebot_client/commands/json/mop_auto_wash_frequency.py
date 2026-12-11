"""Mop Auto-Wash Frequency command module."""

from __future__ import annotations

from enum import StrEnum
from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.events.mop_auto_wash_frequency import (
    MopAutoWashFrequencyEvent,
    WashInfoEvent,
)
from deebot_client.message import HandlingResult, HandlingState

from .common import JsonGetCommand, JsonSetCommand

if TYPE_CHECKING:
    from deebot_client.authentication import Authenticator
    from deebot_client.event_bus import EventBus
    from deebot_client.models import ApiDeviceInfo


class GetMopAutoWashFrequency(JsonGetCommand):
    """Get Mop Auto-Wash Frequency command."""

    NAME = "getWashInfo"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        station = event_bus.capabilities.station
        if station is not None and station.wash_info is not None:
            previous = event_bus.get_last_event(WashInfoEvent)
            merged = dict(previous.data) if isinstance(previous, WashInfoEvent) else {}
            merged.update(data)
            event_bus.notify(WashInfoEvent(merged))
            if data.get("interval") in (None, ""):
                return HandlingResult.success()
        return cls.handle_set_args(event_bus, data)

    @classmethod
    def handle_set_args(
        cls, event_bus: EventBus, args: dict[str, Any]
    ) -> HandlingResult:
        """Project the standard interval without synthesizing native state."""
        event_bus.notify(MopAutoWashFrequencyEvent(int(args["interval"])))
        return HandlingResult.success()


class SetMopAutoWashFrequency(JsonSetCommand):
    """Set Mop Auto-Wash Frequency command."""

    NAME = "setWashInfo"
    get_command = GetMopAutoWashFrequency
    _mqtt_params = MappingProxyType({"interval": InitParam(int)})

    def __init__(self, interval: int) -> None:
        super().__init__({"interval": interval})


class SetNativeWashInfo(JsonSetCommand):
    """Native composite wash command for MQTT observations."""

    NAME = "setWashInfo"
    get_command = GetMopAutoWashFrequency
    _mqtt_params = MappingProxyType(
        {
            "interval": InitParam(int, optional=True),
            "mode": InitParam(int, optional=True),
            "wiseMode": InitParam(int, "wise_mode", optional=True),
            "dryMop": InitParam(int, "dry_mop", optional=True),
            "amount": None,
            "duration": None,
        }
    )

    def __init__(
        self,
        interval: int | None = None,
        *,
        mode: int | None = None,
        wise_mode: int | None = None,
        dry_mop: int | None = None,
    ) -> None:
        args = {
            "interval": interval,
            "mode": mode,
            "wiseMode": wise_mode,
            "dryMop": dry_mop,
        }
        super().__init__(
            {key: value for key, value in args.items() if value is not None}
        )

    def _handle_mqtt_p2p(
        self, event_bus: EventBus, response: dict[str, Any] | str
    ) -> None:
        station = event_bus.capabilities.station
        if (
            station is not None
            and station.wash_info is not None
            and self.handle(event_bus, response).state == HandlingState.SUCCESS
        ):
            event_bus.request_refresh(WashInfoEvent)


class WashSetting(StrEnum):
    """Independently adjustable native wash settings."""

    MODE = "mode"
    FREQUENCY_MODE = "wiseMode"
    INTERVAL = "interval"
    DRY_MOP = "dryMop"


WASH_INTERVALS = (10, 15, 25)


class SetWashInfo(SetNativeWashInfo):
    """Set one wash setting with the corresponding H5 write shape."""

    def __init__(self, setting: WashSetting, value: int) -> None:
        allowed = {
            WashSetting.MODE: (0, 1, 2, 3),
            WashSetting.FREQUENCY_MODE: (0, 1, 2),
            WashSetting.INTERVAL: WASH_INTERVALS,
            WashSetting.DRY_MOP: (0, 1),
        }
        if type(value) is not int or value not in allowed[setting]:
            msg = "Unsupported wash setting"
            raise ValueError(msg)
        super().__init__()
        self._setting = setting
        self._args = {setting.value: value}
        if setting == WashSetting.INTERVAL:
            self._args["wiseMode"] = 0

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        if not isinstance(self._args, dict):
            return HandlingResult(HandlingState.FAILED), {}
        if self._setting == WashSetting.FREQUENCY_MODE:
            current = await GetMopAutoWashFrequency().execute(
                authenticator, device_info, event_bus
            )
            data = (
                current.raw_response.get("resp", current.raw_response)
                .get("body", {})
                .get("data", {})
            )
            if not current.device_reached or not isinstance(data, dict):
                return HandlingResult(HandlingState.FAILED), current.raw_response
            self._args["interval"] = data.get("interval") or 25
        result, response = await super()._execute(authenticator, device_info, event_bus)
        if result.state == HandlingState.SUCCESS:
            # Refresh observed settings without treating delayed state as a failed write.
            await GetMopAutoWashFrequency().execute(
                authenticator, device_info, event_bus
            )
        return result, response


class SetMopAutoWashInterval(SetWashInfo):
    """Set time-based washing as a paired interval and wise-mode setting."""

    def __init__(self, interval: int) -> None:
        super().__init__(WashSetting.INTERVAL, interval)
