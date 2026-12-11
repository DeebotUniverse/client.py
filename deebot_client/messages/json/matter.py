"""Native Matter notifications."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import MatterFabricEvent, MatterPairingEvent
from deebot_client.message import HandlingResult, MessageBodyDataDict

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


def handle_fabrics(event_bus: EventBus, data: list[Any]) -> HandlingResult:
    """Decode the native fabric list."""
    if not all(isinstance(item, dict) for item in data):
        return HandlingResult.analyse()
    event_bus.notify(MatterFabricEvent(data))
    return HandlingResult.success()


class OnChipAgentList(MessageBodyDataDict):
    """Native fabric list notification."""

    NAME = "onChipAgentList"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        fabrics = data.get("data")
        if not isinstance(fabrics, list):
            return HandlingResult.analyse()
        return handle_fabrics(event_bus, fabrics)


class OnChipAgentNet(MessageBodyDataDict):
    """Native commissioning status."""

    NAME = "onChipAgentNet"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(
            MatterPairingEvent(
                data.get("startRsp"), data.get("totalTime"), data.get("leftTime")
            )
        )
        return HandlingResult.success()
