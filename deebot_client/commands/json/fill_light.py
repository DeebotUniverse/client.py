"""Work light commands."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import FillLightEvent
from deebot_client.message import HandlingResult, HandlingState

from .common import JsonGetCommand, JsonSetCommand

if TYPE_CHECKING:
    from deebot_client.authentication import Authenticator
    from deebot_client.event_bus import EventBus
    from deebot_client.models import ApiDeviceInfo


class GetFillLight(JsonGetCommand):
    """Read the native light configuration."""

    NAME = "getFillLight"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        previous = event_bus.get_last_event(FillLightEvent)
        config = dict(previous.data) if isinstance(previous, FillLightEvent) else {}
        config.update(data)
        event_bus.notify(FillLightEvent(config))
        return HandlingResult.success()


class SetFillLight(JsonSetCommand):
    """Write the native light configuration."""

    NAME = "setFillLight"
    get_command = GetFillLight

    def __init__(self, data: dict[str, Any]) -> None:
        super().__init__(dict(data))

    @classmethod
    def _create_from_mqtt(cls, data: dict[str, Any]) -> SetFillLight:
        return cls(data)


class SetWorkLight(SetFillLight):
    """Change work lighting without changing the other light settings."""

    def __init__(self, enable: bool) -> None:
        self._enable = enable
        super().__init__({"workMode": int(enable)})

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        current = await GetFillLight().execute(authenticator, device_info, event_bus)
        data = (
            current.raw_response.get("resp", current.raw_response)
            .get("body", {})
            .get("data", {})
        )
        if not current.device_reached or not isinstance(data, dict) or not data:
            return HandlingResult(HandlingState.FAILED), current.raw_response
        self._args = {**data, "workMode": int(self._enable)}
        return await super()._execute(authenticator, device_info, event_bus)
