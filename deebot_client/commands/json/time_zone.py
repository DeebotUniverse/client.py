"""Native time-zone commands."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.events import TimeZoneEvent
from deebot_client.message import HandlingResult, HandlingState

from .common import ExecuteCommand, JsonCommandMqttP2P, JsonGetCommand

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetTimeZone(JsonGetCommand):
    """Read the robot time zone."""

    NAME = "getTimeZone"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(
            TimeZoneEvent(
                data["code"],
                data.get("tzm"),
                bool(data["isReset"]) if "isReset" in data else None,
            )
        )
        return HandlingResult.success()


class SetTimeZone(ExecuteCommand, JsonCommandMqttP2P):
    """Set the time-zone code without assuming the resulting UTC offset."""

    NAME = "setTimeZone"
    _mqtt_params = MappingProxyType({"code": InitParam(str)})

    def __init__(self, code: str) -> None:
        super().__init__({"code": code})

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        if self.handle(event_bus, response).state == HandlingState.SUCCESS:
            event_bus.request_refresh(TimeZoneEvent)
