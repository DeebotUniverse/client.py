"""Error commands."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.const import ERROR_CODES
from deebot_client.events import ErrorCodesEvent, ErrorEvent, ReminderEvent, StateEvent
from deebot_client.message import HandlingResult, HandlingState, MessageBodyDataDict
from deebot_client.models import State

from .common import (
    ExecuteCommand,
    JsonCommandMqttP2P,
    JsonCommandWithMessageHandling,
    JsonGetCommand,
)

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetError(JsonCommandWithMessageHandling, MessageBodyDataDict):
    """Get error command."""

    NAME = "getError"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        codes = data.get("code")
        if not isinstance(codes, list):
            return HandlingResult.analyse()

        if event_bus.capabilities.error_codes is not None:
            if not all(type(code) is int for code in codes):
                return HandlingResult.analyse()
            event_bus.notify(ErrorCodesEvent(tuple(codes)))

        error: int | None = 0

        if codes:
            # the last error code
            error = codes[-1]

        if error is not None:
            description = ERROR_CODES.get(error)
            if error != 0:
                event_bus.notify(StateEvent(State.ERROR))
            event_bus.notify(ErrorEvent(error, description))
            return HandlingResult.success()

        return HandlingResult.analyse()


class GetReminder(JsonGetCommand):
    """Read native reminders without changing the robot error state."""

    NAME = "getReminder"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        codes = data.get("code")
        if not isinstance(codes, list) or not all(type(code) is int for code in codes):
            return HandlingResult.analyse()
        event_bus.notify(ReminderEvent(tuple(codes)))
        return HandlingResult.success()


class CloseReminders(ExecuteCommand, JsonCommandMqttP2P):
    """Close explicitly identified native reminders."""

    NAME = "setReminder"
    _mqtt_params = MappingProxyType({"code": InitParam(list, "codes")})

    def __init__(self, codes: list[int]) -> None:
        super().__init__({"act": "close", "code": codes})

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        if self.handle(event_bus, response).state == HandlingState.SUCCESS:
            event_bus.request_refresh(ReminderEvent)
