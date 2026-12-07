"""Native Matter fabric and commissioning commands."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import MatterFabricEvent
from deebot_client.message import HandlingResult, HandlingState, MessageBodyDataList
from deebot_client.messages.json.matter import OnChipAgentNet, handle_fabrics

from .common import (
    ExecuteCommand,
    JsonCommandMqttP2P,
    JsonCommandWithMessageHandling,
    JsonGetCommand,
)

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetChipAgentList(JsonCommandWithMessageHandling, MessageBodyDataList):
    """Read the native Matter fabric list."""

    NAME = "getChipAgentList"

    @classmethod
    def _handle_body_data_list(
        cls, event_bus: EventBus, data: list[Any]
    ) -> HandlingResult:
        return handle_fabrics(event_bus, data)


class SetChipAgentList(ExecuteCommand, JsonCommandMqttP2P):
    """Explicitly remove a native fabric or clear the native list."""

    NAME = "setChipAgentList"

    def __init__(self, data: dict[str, Any]) -> None:
        super().__init__(data)

    @classmethod
    def _create_from_mqtt(cls, data: dict[str, Any]) -> SetChipAgentList:
        if data.get("act") == "clear":
            return ClearMatterFabrics()
        if data.get("act") != "del" or data.get("id") is None:
            msg = "Unknown Matter fabric operation"
            raise ValueError(msg)
        return RemoveMatterFabric(data["id"])

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        if self.handle(event_bus, response).state == HandlingState.SUCCESS:
            event_bus.request_refresh(MatterFabricEvent)


class RemoveMatterFabric(SetChipAgentList):
    """Remove an explicitly selected fabric."""

    def __init__(self, fabric_id: str | int) -> None:
        super().__init__({"act": "del", "id": fabric_id})


class ClearMatterFabrics(SetChipAgentList):
    """Explicitly remove all fabrics."""

    def __init__(self) -> None:
        super().__init__({"act": "clear"})


class GetChipAgentNet(JsonGetCommand, OnChipAgentNet):
    """Read the commissioning status; pairing codes remain in the native response."""

    NAME = "getChipAgentNet"


class SetChipAgentNet(ExecuteCommand):
    """Start or stop a native commissioning session explicitly."""

    NAME = "setChipAgentNet"

    def __init__(self, enable: bool) -> None:
        super().__init__({"act": "start" if enable else "stop"})
