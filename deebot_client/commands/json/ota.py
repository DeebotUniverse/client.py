"""Ota command module."""

from __future__ import annotations

from dataclasses import replace
from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.events import OtaEvent
from deebot_client.message import HandlingResult
from deebot_client.messages.json.ota import OnOta

from .common import ExecuteCommand, JsonGetCommand, JsonSetCommand

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetOta(OnOta, JsonGetCommand):
    """Get ota command."""

    NAME = "getOta"

    @classmethod
    def handle_set_args(
        cls, event_bus: EventBus, args: dict[str, Any]
    ) -> HandlingResult:
        """Handle arguments of set command."""
        previous = event_bus.get_last_event(OtaEvent)
        if not isinstance(previous, OtaEvent):
            if "autoSwitch" not in args:
                event_bus.request_refresh(OtaEvent)
                return HandlingResult.success()
            previous = OtaEvent(support_auto=True)
        event_bus.notify(
            replace(
                previous,
                auto_enabled=bool(args["autoSwitch"])
                if "autoSwitch" in args
                else previous.auto_enabled,
                update_once=bool(args["updateOnce"])
                if "updateOnce" in args
                else previous.update_once,
            )
        )
        return HandlingResult.success()


class SetOta(JsonSetCommand):
    """Set ota command."""

    NAME = "setOta"
    get_command = GetOta

    _mqtt_params = MappingProxyType(
        {
            "autoSwitch": InitParam(bool, "auto_enabled", optional=True),
            "updateOnce": InitParam(bool, "update_once", optional=True),
        }
    )

    def __init__(
        self, auto_enabled: bool | None = None, *, update_once: bool | None = None
    ) -> None:
        data = {}
        if auto_enabled is not None:
            data["autoSwitch"] = int(auto_enabled)
        if update_once is not None:
            data["updateOnce"] = int(update_once)
        if not data:
            msg = "An OTA setting is required"
            raise ValueError(msg)
        super().__init__(data)

    @classmethod
    def _create_from_mqtt(cls, data: dict[str, Any]) -> SetOta:
        return SetOta(
            bool(data["autoSwitch"]) if "autoSwitch" in data else None,
            update_once=bool(data["updateOnce"]) if "updateOnce" in data else None,
        )


class ScheduleOtaOnce(SetOta):
    """Request the native one-time firmware update."""

    def __init__(self) -> None:
        super().__init__(update_once=True)


class StartOta(ExecuteCommand):
    """Explicitly start an available firmware update after caller readiness checks."""

    NAME = "ota"

    def __init__(self) -> None:
        super().__init__({"act": "start"})
