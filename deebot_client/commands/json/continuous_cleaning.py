"""Continuous cleaning (break point) command module."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import BreakPointStatusEvent, ContinuousCleaningEvent
from deebot_client.message import HandlingResult

from .common import GetEnableCommand, JsonGetCommand, SetEnableCommand

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetContinuousCleaning(GetEnableCommand):
    """Get continuous cleaning command."""

    NAME = "getBreakPoint"
    EVENT_TYPE = ContinuousCleaningEvent


class SetContinuousCleaning(SetEnableCommand):
    """Set continuous cleaning command."""

    NAME = "setBreakPoint"
    get_command = GetContinuousCleaning


class GetBreakPointStatus(JsonGetCommand):
    """Read continuous cleaning status without changing its setting."""

    NAME = "getBreakPointStatus"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(BreakPointStatusEvent(data["status"]))
        return HandlingResult.success()
