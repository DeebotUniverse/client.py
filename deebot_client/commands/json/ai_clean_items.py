"""AI cleaning item commands."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.events import AICleanItemsEvent
from deebot_client.message import HandlingResult, HandlingState

from .common import JsonGetCommand, JsonSetCommand

if TYPE_CHECKING:
    from deebot_client.authentication import Authenticator
    from deebot_client.event_bus import EventBus
    from deebot_client.models import ApiDeviceInfo


class GetAICleanItems(JsonGetCommand):
    """Read AI item states."""

    NAME = "getAICleanItemState"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        previous = event_bus.get_last_event(AICleanItemsEvent)
        items = dict(previous.items) if isinstance(previous, AICleanItemsEvent) else {}
        items.update({item["type"]: item["state"] for item in data["items"]})
        event_bus.notify(AICleanItemsEvent(items))
        return HandlingResult.success()


class SetAICleanItems(JsonSetCommand):
    """Write the explicitly selected AI items."""

    NAME = "setAICleanItemState"
    get_command = GetAICleanItems
    _mqtt_params = MappingProxyType({"items": InitParam(list)})

    def __init__(self, items: list[dict[str, int]]) -> None:
        super().__init__({"items": items})


class SetParticulateCleaning(SetAICleanItems):
    """Set particulate cleaning using the H5 conflict resolution."""

    def __init__(self, enable: bool, resolve_conflict: bool = False) -> None:
        self._enable = enable
        self._resolve_conflict = resolve_conflict
        super().__init__([{"type": 1, "state": int(enable)}])

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        items = [{"type": 1, "state": int(self._enable)}]
        if self._enable:
            current = await GetAICleanItems().execute(
                authenticator, device_info, event_bus
            )
            data = (
                current.raw_response.get("resp", current.raw_response)
                .get("body", {})
                .get("data", {})
            )
            if not current.device_reached or not isinstance(data, dict):
                return HandlingResult(HandlingState.FAILED), current.raw_response
            state = next(
                (item["state"] for item in data.get("items", []) if item["type"] == 3),
                None,
            )
            if type(state) is not int or state not in (0, 1):
                return HandlingResult(HandlingState.FAILED), current.raw_response
            if state == 1:
                if not self._resolve_conflict:
                    return HandlingResult(HandlingState.FAILED), current.raw_response
                items.append({"type": 3, "state": 0})
        self._args = {"items": items}
        return await super()._execute(authenticator, device_info, event_bus)
