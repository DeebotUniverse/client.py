"""Do-not-disturb commands."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.events import QuietHoursEvent
from deebot_client.message import HandlingResult

from .common import JsonGetCommand, JsonSetCommand

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetBlock(JsonGetCommand):
    """Read native quiet hours."""

    NAME = "getBlock"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(
            QuietHoursEvent(bool(data["enable"]), data["start"], data["end"])
        )
        return HandlingResult.success()


class SetBlock(JsonSetCommand):
    """Write the full native quiet-hours interval."""

    NAME = "setBlock"
    get_command = GetBlock
    _mqtt_params = MappingProxyType(
        {"enable": InitParam(bool), "start": InitParam(str), "end": InitParam(str)}
    )

    def __init__(self, enable: bool, start: str, end: str) -> None:
        super().__init__({"enable": int(enable), "start": start, "end": end})
