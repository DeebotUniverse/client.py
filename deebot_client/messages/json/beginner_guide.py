"""Native first-configuration guide notifications."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import BeginnerGuideEvent
from deebot_client.message import HandlingResult, MessageBodyDataDict

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class OnBeginnerOnlineGuide(MessageBodyDataDict):
    """Receive the current native guide state."""

    NAME = "onBeginnerOnlineGuide"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(BeginnerGuideEvent(data))
        return HandlingResult.success()
