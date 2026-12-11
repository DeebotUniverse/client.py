"""Native quick command notifications."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import QuickCommandEvent
from deebot_client.message import HandlingResult, MessageBodyData

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class OnQuickCommand(MessageBodyData):
    """Apply a map-specific scenario list update."""

    NAME = "onQuickCommand"

    @classmethod
    def _handle_body_data(
        cls, event_bus: EventBus, data: dict[str, Any] | list[Any]
    ) -> HandlingResult:
        updates = data.get("data") if isinstance(data, dict) else data
        if not isinstance(updates, list) or not all(
            isinstance(item, dict)
            and isinstance(item.get("mid"), str)
            and item["mid"]
            and isinstance(item.get("array"), list)
            and all(isinstance(scenario, dict) for scenario in item["array"])
            for item in updates
        ):
            return HandlingResult.analyse()
        previous = event_bus.get_last_event(QuickCommandEvent)
        maps = {item["mid"]: item for item in previous.maps} if previous else {}
        maps.update({item["mid"]: item for item in updates})
        event_bus.notify(QuickCommandEvent(list(maps.values())))
        return HandlingResult.success()
