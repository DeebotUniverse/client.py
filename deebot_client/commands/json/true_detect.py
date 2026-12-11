"""True detect command module."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import TrueDetectEvent
from deebot_client.message import HandlingResult, HandlingState

from .common import GetEnableCommand, SetEnableCommand

if TYPE_CHECKING:
    from deebot_client.authentication import Authenticator
    from deebot_client.event_bus import EventBus
    from deebot_client.models import ApiDeviceInfo


class GetTrueDetect(GetEnableCommand):
    """Get multimap state command."""

    NAME = "getTrueDetect"
    EVENT_TYPE = TrueDetectEvent

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(TrueDetectEvent(bool(data["enable"]), data.get("level")))
        return HandlingResult.success()


class SetTrueDetect(SetEnableCommand):
    """Set multimap state command."""

    NAME = "setTrueDetect"
    get_command = GetTrueDetect

    def __init__(self, enable: bool, *, level: int | None = None) -> None:
        super().__init__(enable)
        if level is not None and isinstance(self._args, dict):
            self._args["level"] = level

    @classmethod
    def _create_from_mqtt(cls, data: dict[str, Any]) -> SetTrueDetect:
        if "enable" not in data:
            msg = "Missing enable field"
            raise ValueError(msg)
        return cls(bool(data["enable"]), level=data.get("level"))


class SetTrueDetectWithLevel(SetTrueDetect):
    """Obstacle avoidance variant including the sensitivity level."""

    def __init__(self, enable: bool, *, level: int | None = None) -> None:
        super().__init__(enable)
        self._level = level

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        read = await GetTrueDetect().execute(authenticator, device_info, event_bus)
        current = event_bus.get_last_event(TrueDetectEvent)
        if (
            not read.device_reached
            or current is None
            or not isinstance(self._args, dict)
        ):
            return HandlingResult(HandlingState.FAILED), read.raw_response
        level = self._level if self._level is not None else current.level
        if level not in (0, 1):
            return HandlingResult(HandlingState.FAILED), {}
        self._args["level"] = level
        result, response = await super()._execute(authenticator, device_info, event_bus)
        if result.state == HandlingState.SUCCESS:
            await GetTrueDetect().execute(authenticator, device_info, event_bus)
        return result, response
