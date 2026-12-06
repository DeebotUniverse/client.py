"""Auto empty commands."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events.auto_empty import Frequency
from deebot_client.messages.json.auto_empty import OnAutoEmpty
from deebot_client.util import get_enum

from .common import ExecuteCommand, JsonGetCommand

if TYPE_CHECKING:
    from deebot_client.commands import StationAction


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


class AutoEmptyStationAction(ExecuteCommand):
    """Station action for models, which control the station via setAutoEmpty.

    Older auto-empty stations (e.g. DEEBOT N8 series) do not support
    the "stationAction" command. Emptying the dustbin is started with
    "setAutoEmpty" and {"act": "start"} instead.
    Not registered in COMMANDS as it shares its name with SetAutoEmpty.
    """

    NAME = "setAutoEmpty"

    def __init__(self, action: StationAction) -> None:
        # Imported here to avoid a circular import
        from deebot_client.commands import StationAction  # noqa: PLC0415

        if action is not StationAction.EMPTY_DUSTBIN:
            msg = f"Station action {action.name} is not supported"
            raise ValueError(msg)
        super().__init__({"act": "start"})
