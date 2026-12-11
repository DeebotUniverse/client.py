"""Native schedule notifications."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import NextScheduleEvent, ScheduleEvent
from deebot_client.message import (
    HandlingResult,
    MessageBodyData,
)

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class OnSchedule(MessageBodyData):
    """Updated schedule list."""

    NAME = "onSched_V2"

    @classmethod
    def _handle_body_data(
        cls, event_bus: EventBus, data: dict[str, Any] | list[Any]
    ) -> HandlingResult:
        schedules = data.get("data") if isinstance(data, dict) else data
        if not isinstance(schedules, list) or not all(
            isinstance(schedule, dict) for schedule in schedules
        ):
            return HandlingResult.analyse()
        event_bus.notify(ScheduleEvent(schedules))
        return HandlingResult.success()


class OnNextSchedule(MessageBodyData):
    """Updated upcoming schedule list."""

    NAME = "onNextSched"

    @classmethod
    def _handle_body_data(
        cls, event_bus: EventBus, data: dict[str, Any] | list[Any]
    ) -> HandlingResult:
        schedules = data.get("data") if isinstance(data, dict) else data
        if not isinstance(schedules, list):
            return HandlingResult.analyse()
        event_bus.notify(NextScheduleEvent(schedules))
        return HandlingResult.success()
