"""Stats commands."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import StatsEvent, TotalStatsEvent, WorkProgressEvent
from deebot_client.message import HandlingResult, MessageBodyDataDict

from .common import JsonCommandWithMessageHandling, JsonGetCommand

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetStats(JsonCommandWithMessageHandling, MessageBodyDataDict):
    """Get stats command."""

    NAME = "getStats"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        stats_event = StatsEvent(
            area=data.get("area"),
            time=data.get("time"),
            type=data.get("type"),
        )
        event_bus.notify(stats_event)
        return HandlingResult.success()


class GetTotalStats(JsonCommandWithMessageHandling, MessageBodyDataDict):
    """Get stats command."""

    NAME = "getTotalStats"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        stats_event = TotalStatsEvent(data["area"], data["time"], data["count"])
        event_bus.notify(stats_event)
        return HandlingResult.success()


class GetWorkProgressReport(JsonGetCommand):
    """Read the progress of native operations."""

    NAME = "getWorkProgressReport"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(
            WorkProgressEvent(
                clean=data.get("clean"), wash=data.get("wash"), dry=data.get("dry")
            )
        )
        return HandlingResult.success()
