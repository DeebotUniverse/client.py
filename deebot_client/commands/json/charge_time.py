"""Off-peak charging time commands."""

from __future__ import annotations

import re
from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.events import ChargeTimeEvent
from deebot_client.message import HandlingResult, HandlingState

from .common import JsonGetCommand, JsonSetCommand

if TYPE_CHECKING:
    from deebot_client.authentication import Authenticator
    from deebot_client.event_bus import EventBus
    from deebot_client.models import ApiDeviceInfo


def _is_time(value: object) -> bool:
    return (
        isinstance(value, str)
        and re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value) is not None
    )


class GetChargeTime(JsonGetCommand):
    """Read the off-peak charging window."""

    NAME = "getChargeTime"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(
            ChargeTimeEvent(bool(data["enable"]), data["start"], data["end"])
        )
        return HandlingResult.success()


class SetChargeTime(JsonSetCommand):
    """Set the off-peak charging window, preserving unspecified times."""

    NAME = "setChargeTime"
    get_command = GetChargeTime
    _mqtt_params = MappingProxyType(
        {
            "enable": InitParam(bool),
            "start": InitParam(str, optional=True),
            "end": InitParam(str, optional=True),
        }
    )

    def __init__(
        self, enable: bool, start: str | None = None, end: str | None = None
    ) -> None:
        if any(value is not None and not _is_time(value) for value in (start, end)):
            msg = "Expected a charging time in HH:MM format"
            raise ValueError(msg)
        self._start = start
        self._end = end
        super().__init__(
            {
                "enable": int(enable),
                **({"start": start} if start is not None else {}),
                **({"end": end} if end is not None else {}),
            }
        )

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        if self._start is None or self._end is None:
            current = await GetChargeTime().execute(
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
                or not isinstance(self._args, dict)
            ):
                return HandlingResult(HandlingState.FAILED), current.raw_response
            start = self._start if self._start is not None else data.get("start")
            end = self._end if self._end is not None else data.get("end")
            if not _is_time(start) or not _is_time(end):
                return HandlingResult(HandlingState.FAILED), current.raw_response
            self._args.update({"start": start, "end": end})
        return await super()._execute(authenticator, device_info, event_bus)

    def _handle_mqtt_p2p(
        self, event_bus: EventBus, response: dict[str, Any] | str
    ) -> None:
        if self._start is None or self._end is None:
            if self.handle(event_bus, response).state == HandlingState.SUCCESS:
                event_bus.request_refresh(ChargeTimeEvent)
        else:
            super()._handle_mqtt_p2p(event_bus, response)
