"""Volume command module."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.events import VolumeEvent
from deebot_client.message import HandlingResult, HandlingState

from .common import JsonGetCommand, JsonSetCommand

if TYPE_CHECKING:
    from deebot_client.authentication import Authenticator
    from deebot_client.event_bus import EventBus
    from deebot_client.models import ApiDeviceInfo


class GetVolume(JsonGetCommand):
    """Get volume command."""

    NAME = "getVolume"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        event_bus.notify(VolumeEvent(volume=data["volume"], maximum=data.get("total")))
        return HandlingResult.success()


class SetVolume(JsonSetCommand):
    """Set volume command."""

    NAME = "setVolume"
    get_command = GetVolume
    _mqtt_params = MappingProxyType(
        {
            "volume": InitParam(int),
            "total": InitParam(int, optional=True),
        }
    )

    def __init__(self, volume: int, *, total: int | None = None) -> None:
        super().__init__(
            {"volume": volume, **({"total": total} if total is not None else {})}
        )


class SetVolumeWithTotal(SetVolume):
    """Volume variant including the current maximum."""

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        read = await GetVolume().execute(authenticator, device_info, event_bus)
        volume = event_bus.get_last_event(VolumeEvent)
        if (
            not read.device_reached
            or volume is None
            or volume.maximum is None
            or not isinstance(self._args, dict)
        ):
            return HandlingResult(HandlingState.FAILED), read.raw_response
        self._args["total"] = volume.maximum
        self._args["volume"] = min(self._args["volume"], volume.maximum)
        result, response = await super()._execute(authenticator, device_info, event_bus)
        if result.state == HandlingState.SUCCESS:
            await GetVolume().execute(authenticator, device_info, event_bus)
        return result, response
