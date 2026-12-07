"""Native display demonstration commands."""

from __future__ import annotations

from typing import NotRequired, TypedDict

from deebot_client.messages.json.display import OnDisplayStats

from .common import ExecuteCommand, JsonGetCommand


class DisplayParameters(TypedDict):
    """Native demonstration command fields."""

    type: int
    mode: NotRequired[int]
    water: NotRequired[int]
    speed: NotRequired[int]
    moveSpeed: NotRequired[int]
    param1: NotRequired[int]
    param2: NotRequired[int]
    param3: NotRequired[int]
    param4: NotRequired[int]
    param5: NotRequired[int]


class Display(ExecuteCommand):
    """Execute an explicit native demonstration action."""

    NAME = "display"

    def __init__(self, data: DisplayParameters) -> None:
        super().__init__(dict(data))


class StartIRRemoteDemo(Display):
    """Start the infrared demonstration mode from the native store menu."""

    def __init__(self) -> None:
        super().__init__({"type": 18})


class GetDisplayStats(JsonGetCommand, OnDisplayStats):
    """Read the separate native demonstration counters."""

    NAME = "getDisplayStats"


class ClearDisplayStats(ExecuteCommand):
    """Explicitly clear demonstration counters."""

    NAME = "setDisplayStats"

    def __init__(self) -> None:
        super().__init__({"type": "clear"})
