"""Native AI map notifications."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events.map import AIMapEvent
from deebot_client.message import HandlingResult, MessageBodyDataDict

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class OnAIMapV2(MessageBodyDataDict):
    """Native AI map snapshot."""

    NAME = "onAIMap_V2"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        points = data.get("pointValue")
        if not isinstance(points, list) or not isinstance(data.get("mid"), str):
            return HandlingResult.analyse()
        event_bus.notify(AIMapEvent(data["mid"], data.get("cid"), points))
        return HandlingResult.success()
