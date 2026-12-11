"""Drying duration commands."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.events.station import DryingDurationEvent
from deebot_client.message import HandlingResult

from .common import JsonGetCommand, JsonSetCommand

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetDryingDuration(JsonGetCommand):
    """Read the drying duration in minutes."""

    NAME = "getDryingDuration"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(DryingDurationEvent(int(data["duration"])))
        return HandlingResult.success()


class SetDryingDuration(JsonSetCommand):
    """Set the drying duration in minutes."""

    NAME = "setDryingDuration"
    get_command = GetDryingDuration
    _mqtt_params = MappingProxyType({"duration": InitParam(int)})

    def __init__(self, duration: int) -> None:
        if type(duration) is not int or duration not in (120, 180, 240):
            msg = "Unsupported drying duration"
            raise ValueError(msg)
        super().__init__({"duration": duration})
