"""Auto empty commands."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.events.auto_empty import AutoEmptyDetailsEvent, Frequency
from deebot_client.message import HandlingResult, HandlingState
from deebot_client.messages.json.auto_empty import OnAutoEmpty
from deebot_client.util import get_enum

from .common import ExecuteCommand, JsonCommandMqttP2P, JsonGetCommand

if TYPE_CHECKING:
    from deebot_client.authentication import Authenticator
    from deebot_client.event_bus import EventBus
    from deebot_client.models import ApiDeviceInfo


class GetAutoEmpty(OnAutoEmpty, JsonGetCommand):
    """Get auto empty command."""

    NAME = "getAutoEmpty"


class SetAutoEmpty(ExecuteCommand):
    """Set auto empty command."""

    NAME = "setAutoEmpty"

    def __init__(
        self, enable: bool | None = None, frequency: Frequency | str | None = None
    ) -> None:
        if frequency is not None and not isinstance(frequency, Frequency):
            frequency = get_enum(Frequency, frequency)

        params: dict[str, Any] = {}
        if enable is not None:
            params["enable"] = int(enable)
        if frequency:
            params["frequency"] = frequency.value
        super().__init__(params)


class SetAutoEmptyWithIntensity(SetAutoEmpty, JsonCommandMqttP2P):
    """Set the paired auto-empty configuration without guessing intensity."""

    _mqtt_params = MappingProxyType(
        {
            "enable": InitParam(bool, optional=True),
            "frequency": InitParam(str, optional=True),
            "intensity": InitParam(int, optional=True),
            "status": None,
        }
    )

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        station = event_bus.capabilities.station
        if (
            station is not None
            and station.auto_empty_details is not None
            and self.handle(event_bus, response).state == HandlingState.SUCCESS
        ):
            event_bus.request_refresh(AutoEmptyDetailsEvent)

    def __init__(
        self,
        enable: bool | None = None,
        frequency: Frequency | str | None = None,
        *,
        intensity: int | None = None,
    ) -> None:
        super().__init__(enable, None if frequency == "manual" else frequency)
        if frequency == "manual" and isinstance(self._args, dict):
            self._args["frequency"] = frequency
        self._intensity = intensity

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        current = await GetAutoEmpty().execute(authenticator, device_info, event_bus)
        observed = event_bus.get_last_event(AutoEmptyDetailsEvent)
        if (
            not current.device_reached
            or observed is None
            or type(observed.intensity) is not int
            or observed.frequency is None
        ):
            return HandlingResult(HandlingState.FAILED), current.raw_response
        if not isinstance(self._args, dict):
            return HandlingResult(HandlingState.FAILED), {}
        enabled = self._args.get(
            "enable", 1 if "frequency" in self._args else int(observed.enabled)
        )
        frequency = self._args.get("frequency", observed.frequency)
        intensity = (
            self._intensity if self._intensity is not None else observed.intensity
        )
        if intensity not in (0, 1):
            return HandlingResult(HandlingState.FAILED), {}
        self._args = {"enable": enabled, "frequency": frequency, "intensity": intensity}
        result, response = await super()._execute(authenticator, device_info, event_bus)
        if result.state == HandlingState.SUCCESS:
            await GetAutoEmpty().execute(authenticator, device_info, event_bus)
        return result, response


class SetAutoEmptyIntensity(SetAutoEmptyWithIntensity):
    """Set only the native intensity while preserving the other settings."""

    def __init__(self, intensity: int) -> None:
        if type(intensity) is not int or intensity not in (0, 1):
            msg = "Expected an auto-empty intensity of 0 or 1"
            raise ValueError(msg)
        super().__init__(intensity=intensity)
