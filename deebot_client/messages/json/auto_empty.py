"""Auto empty messages."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events.auto_empty import (
    AutoEmptyDetailsEvent,
    AutoEmptyEvent,
    Frequency,
)
from deebot_client.message import HandlingResult, MessageBodyDataDict

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class OnAutoEmpty(MessageBodyDataDict):
    """On auto empty message."""

    NAME = "onAutoEmpty"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        frequency: Frequency | None = None
        station = event_bus.capabilities.station
        extended = station is not None and station.auto_empty_details is not None
        frequency_str = data.get("frequency")
        if frequency_str and not (extended and frequency_str == "manual"):
            frequency = Frequency(frequency_str)
        enabled = bool(data["enable"])
        event_bus.notify(AutoEmptyEvent(enabled, frequency))
        if extended:
            event_bus.notify(
                AutoEmptyDetailsEvent(
                    enabled, frequency_str, data.get("intensity"), data.get("status")
                )
            )
        return HandlingResult.success()
