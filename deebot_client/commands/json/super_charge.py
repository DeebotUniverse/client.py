"""Fast charging commands."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.events import SuperChargeEvent
from deebot_client.message import HandlingResult, HandlingState

from .common import JsonGetCommand, JsonSetCommand

if TYPE_CHECKING:
    from deebot_client.authentication import Authenticator
    from deebot_client.event_bus import EventBus
    from deebot_client.models import ApiDeviceInfo


class GetSuperCharge(JsonGetCommand):
    """Read fast charging settings."""

    NAME = "getReCharge"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(SuperChargeEvent(bool(data["enable"]), data["level"]))
        return HandlingResult.success()


class SetSuperCharge(JsonSetCommand):
    """Set fast charging with the selected or current level."""

    NAME = "setReCharge"
    get_command = GetSuperCharge
    _mqtt_params = MappingProxyType(
        {"enable": InitParam(bool), "level": InitParam(int, optional=True)}
    )

    def __init__(self, enable: bool, level: int | None = None) -> None:
        if level is not None and (type(level) is not int or level not in (0, 1)):
            msg = "Unsupported fast charging level"
            raise ValueError(msg)
        self._level = level
        super().__init__(
            {"enable": int(enable), **({"level": level} if level is not None else {})}
        )

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        if self._level is None:
            current = await GetSuperCharge().execute(
                authenticator, device_info, event_bus
            )
            data = (
                current.raw_response.get("resp", current.raw_response)
                .get("body", {})
                .get("data", {})
            )
            if (
                not current.device_reached
                or not isinstance(data, dict)
                or type(data.get("level")) is not int
                or data["level"] not in (0, 1)
                or not isinstance(self._args, dict)
            ):
                return HandlingResult(HandlingState.FAILED), current.raw_response
            self._args["level"] = data["level"]
        return await super()._execute(authenticator, device_info, event_bus)

    def _handle_mqtt_p2p(
        self, event_bus: EventBus, response: dict[str, Any] | str
    ) -> None:
        if self._level is None:
            if self.handle(event_bus, response).state == HandlingState.SUCCESS:
                event_bus.request_refresh(SuperChargeEvent)
        else:
            super()._handle_mqtt_p2p(event_bus, response)
