"""Native diagnostic notifications."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import DebugMessageEvent, ModuleDetailEvent
from deebot_client.message import HandlingResult, MessageBodyDataDict

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class OnModuleDetail(MessageBodyDataDict):
    """Receive the native diagnostic module and its content."""

    NAME = "onModuleDetail"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        if not isinstance(data.get("type"), str):
            return HandlingResult.analyse()
        event_bus.notify(ModuleDetailEvent(data))
        return HandlingResult.success()


class OnDebugMsg(MessageBodyDataDict):
    """Receive native debug text."""

    NAME = "onDebugMsg"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        value = data.get("value")
        if not isinstance(value, str):
            return HandlingResult.analyse()
        event_bus.notify(DebugMessageEvent(value))
        return HandlingResult.success()
