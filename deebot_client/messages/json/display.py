"""Native demonstration statistics."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import DisplayStatsEvent
from deebot_client.message import HandlingResult, MessageBodyDataDict

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class OnDisplayStats(MessageBodyDataDict):
    """Read demonstration statistics without changing regular cleaning totals."""

    NAME = "onDisplayStats"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(DisplayStatsEvent(data))
        return HandlingResult.success()
