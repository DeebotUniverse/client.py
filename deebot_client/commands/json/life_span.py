"""Life span commands."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.events import JsonLifeSpan, LifeSpan, LifeSpanEvent
from deebot_client.logging_filter import get_logger
from deebot_client.message import HandlingResult, HandlingState, MessageBodyDataList

from .common import ExecuteCommand, JsonCommandMqttP2P, JsonCommandWithMessageHandling

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus
    from deebot_client.util import LST

_LOGGER = get_logger(__name__)
_REPORTED_UNKNOWN_TYPES: set[str] = set()


class GetLifeSpan(JsonCommandWithMessageHandling, MessageBodyDataList):
    """Get life span command."""

    NAME = "getLifeSpan"

    def __init__(self, life_spans: LST[LifeSpan | JsonLifeSpan]) -> None:
        args = [life_span.value for life_span in life_spans]
        super().__init__(args)

    @classmethod
    def _handle_body_data_list(
        cls, event_bus: EventBus, data: list[dict[str, Any]]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        unknown_types: list[str] = []
        for component in data:
            component_type: LifeSpan | JsonLifeSpan
            try:
                component_type = LifeSpan(component["type"])
            except ValueError:
                try:
                    native_type = JsonLifeSpan(component["type"])
                except ValueError:
                    unknown_types.append(component["type"])
                    continue
                if native_type not in event_bus.capabilities.life_span.types:
                    unknown_types.append(component["type"])
                    continue
                component_type = native_type

            left = int(component["left"])
            total = int(component["total"])

            if total <= 0:
                raise ValueError("total not positive!")

            percent = round((left / total) * 100, 2)
            event_bus.notify(LifeSpanEvent(component_type, percent, left))

        if unknown_types:
            if new_types := set(unknown_types) - _REPORTED_UNKNOWN_TYPES:
                _REPORTED_UNKNOWN_TYPES.update(new_types)
                _LOGGER.warning(
                    "Unknown LifeSpan types skipped: %s. Please report them",
                    sorted(new_types),
                )
            if already_reported := set(unknown_types) - new_types:
                _LOGGER.debug(
                    "Unknown LifeSpan types skipped: %s", sorted(already_reported)
                )

        return HandlingResult.success()


class ResetLifeSpan(ExecuteCommand, JsonCommandMqttP2P):
    """Reset life span command."""

    NAME = "resetLifeSpan"
    _mqtt_params = MappingProxyType({"type": InitParam(LifeSpan, "life_span")})

    def __init__(self, life_span: LifeSpan) -> None:
        super().__init__({"type": life_span.value})

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        """Handle response received over the mqtt channel "p2p"."""
        result = self.handle(event_bus, response)
        if result.state == HandlingState.SUCCESS:
            event_bus.request_refresh(LifeSpanEvent)


class ResetJsonLifeSpan(ResetLifeSpan):
    """Reset an additional JSON component or a standard component."""

    _mqtt_params = MappingProxyType({"type": InitParam(str, "life_span")})

    def __init__(self, life_span: LifeSpan | JsonLifeSpan | str) -> None:
        if isinstance(life_span, str) and not isinstance(
            life_span, (LifeSpan, JsonLifeSpan)
        ):
            try:
                life_span = LifeSpan(life_span)
            except ValueError:
                life_span = JsonLifeSpan(life_span)
        ExecuteCommand.__init__(self, {"type": life_span.value})
