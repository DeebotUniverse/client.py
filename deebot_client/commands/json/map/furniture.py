"""Furniture map commands."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from deebot_client.command import InitParam
from deebot_client.commands.json.common import (
    ExecuteCommand,
    JsonCommandMqttP2P,
    JsonGetCommand,
)
from deebot_client.messages.json.map.furniture import OnFurnitureInfoV2

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class FurnitureEdit(TypedDict):
    """Native furniture change."""

    act: str
    fid: str | int
    content: NotRequired[str]
    info: NotRequired[str]


class GetFurnitureInfoV2(JsonGetCommand, OnFurnitureInfoV2):
    """Get furniture on a map."""

    NAME = "getFurnitureInfo_V2"

    def __init__(self, map_id: str) -> None:
        super().__init__({"mid": map_id})


class SetFurnitureInfoV2(ExecuteCommand, JsonCommandMqttP2P):
    """Change furniture on a map."""

    NAME = "setFurnitureInfo_V2"
    _mqtt_params = MappingProxyType(
        {"mid": InitParam(str, "map_id"), "info": InitParam(list)}
    )

    def __init__(self, map_id: str, info: list[FurnitureEdit]) -> None:
        super().__init__({"mid": map_id, "info": info})

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        self.handle(event_bus, response)


class SetFurniture(SetFurnitureInfoV2):
    """Add or modify furniture with native content and info fields."""

    def __init__(
        self, map_id: str, fid: str | int, content: str, info: str, add: bool
    ) -> None:
        super().__init__(
            map_id,
            [
                {
                    "act": "add" if add else "mod",
                    "fid": fid,
                    "content": content,
                    "info": info,
                }
            ],
        )


class DeleteFurniture(SetFurnitureInfoV2):
    """Delete an identified furniture object."""

    def __init__(self, map_id: str, fid: str | int) -> None:
        super().__init__(map_id, [{"act": "del", "fid": fid}])
