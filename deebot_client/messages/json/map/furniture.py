"""Furniture map notifications."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events.map import FurnitureEvent
from deebot_client.message import HandlingResult, HandlingState, MessageBodyDataDict

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class OnFurnitureInfoV2(MessageBodyDataDict):
    """Native furniture snapshot."""

    NAME = "onFurnitureInfo_V2"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(FurnitureEvent(data["mid"], data["info"]))
        return HandlingResult.success()


class OnFurnitureInfoUpdate(MessageBodyDataDict):
    """Refresh furniture after a native change notification."""

    NAME = "onFurnitureInfoUpdate"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        if (
            data.get("mid")
            and (capability := event_bus.capabilities.map)
            and capability.furniture
        ):
            return HandlingResult(
                HandlingState.SUCCESS,
                requested_commands=[capability.furniture.execute(data["mid"])],
            )
        return HandlingResult.analyse()
