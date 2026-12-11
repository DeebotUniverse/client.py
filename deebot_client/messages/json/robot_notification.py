"""Transient robot notifications."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import RobotNotificationEvent
from deebot_client.message import HandlingResult, MessageBodyDataDict

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class OnEvt(MessageBodyDataDict):
    """Read a native notification without altering the robot error state."""

    NAME = "onEvt"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        code = data.get("code")
        if type(code) is not int:
            return HandlingResult.analyse()
        event_bus.notify(RobotNotificationEvent(code))
        return HandlingResult.success()
