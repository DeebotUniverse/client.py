"""Automatic detergent dispensing commands."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import AutoAddCleanerEvent
from deebot_client.message import HandlingResult, HandlingState

from .common import GetEnableCommand, SetEnableCommand

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetAutoAddCleaner(GetEnableCommand):
    """Read automatic detergent dispensing."""

    NAME = "getCfState"
    EVENT_TYPE = AutoAddCleanerEvent

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        previous = event_bus.get_last_event(AutoAddCleanerEvent)
        if not isinstance(previous, AutoAddCleanerEvent):
            previous = None
        enabled = data.get("enable", previous.enabled if previous else None)
        if enabled not in (0, 1):
            return HandlingResult(HandlingState.FAILED)
        state = data.get("state", previous.state if previous else None)
        errors = data.get("error", previous.errors if previous else None)
        event_bus.notify(
            AutoAddCleanerEvent(
                bool(enabled), state, tuple(errors) if errors is not None else None
            )
        )
        return HandlingResult.success()


class SetAutoAddCleaner(SetEnableCommand):
    """Enable or disable automatic detergent dispensing."""

    NAME = "setCfState"
    get_command = GetAutoAddCleaner
