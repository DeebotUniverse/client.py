"""Native patrol points."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from deebot_client.command import InitParam
from deebot_client.commands.json.common import (
    ExecuteCommand,
    JsonCommandMqttP2P,
    JsonGetCommand,
)
from deebot_client.messages.json.map.points import OnMapPoint

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class MapPoint(TypedDict):
    """Native point record; add has no pid, deletion only has pid."""

    pid: NotRequired[int | str]
    x: NotRequired[int]
    y: NotRequired[int]


class GetMapPoint(JsonGetCommand, OnMapPoint):
    """Read the saved points on a map."""

    NAME = "getMapPoint"

    def __init__(self, map_id: str) -> None:
        super().__init__({"mid": map_id})


class SetMapPoint(ExecuteCommand, JsonCommandMqttP2P):
    """Change saved points in a native batch."""

    NAME = "setMapPoint"
    _mqtt_params = MappingProxyType(
        {
            "mid": InitParam(str, "map_id"),
            "act": InitParam(str, "action"),
            "pointValue": InitParam(list, "points"),
        }
    )

    def __init__(self, map_id: str, action: str, points: list[MapPoint]) -> None:
        super().__init__({"mid": map_id, "act": action, "pointValue": points})

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        self.handle(event_bus, response)


class AddMapPoints(SetMapPoint):
    """Add saved points."""

    def __init__(self, map_id: str, points: list[tuple[int, int]]) -> None:
        super().__init__(map_id, "add", [{"x": x, "y": y} for x, y in points])


class ModifyMapPoints(SetMapPoint):
    """Modify saved points."""

    def __init__(self, map_id: str, points: list[tuple[int | str, int, int]]) -> None:
        super().__init__(
            map_id, "mod", [{"pid": pid, "x": x, "y": y} for pid, x, y in points]
        )


class DeleteMapPoints(SetMapPoint):
    """Delete saved points."""

    def __init__(self, map_id: str, ids: list[int | str]) -> None:
        super().__init__(map_id, "del", [{"pid": pid} for pid in ids])


class GoToMapPoint(ExecuteCommand):
    """Navigate to native map coordinates."""

    NAME = "clean_V2"

    def __init__(self, x: int, y: int) -> None:
        super().__init__(
            {
                "act": "start",
                "content": {"type": "mapPoint", "value": f"{x},{y}"},
                "router": "plan",
            }
        )
