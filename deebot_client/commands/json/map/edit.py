"""Map subset editing commands."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

from deebot_client.command import InitParam
from deebot_client.commands.json.common import ExecuteCommand, JsonCommandMqttP2P
from deebot_client.events import CachedMapInfoEvent, MapSetType
from deebot_client.events.map import MapFeatureType
from deebot_client.message import HandlingState

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class MapSubsetEdit(TypedDict):
    """Native map subset change."""

    type: str
    act: str
    mssid: NotRequired[str]
    value: NotRequired[str | int]
    name: NotRequired[str]
    subtype: NotRequired[str | int]
    isCustom: NotRequired[str]
    material: NotRequired[str]
    pet: NotRequired[int]
    index: NotRequired[int]
    dirty: NotRequired[int]
    id: NotRequired[str | int]
    angle: NotRequired[int]


class SetMapSetV2(ExecuteCommand, JsonCommandMqttP2P):
    """Apply a batch of native map subset edits."""

    NAME = "setMapSet_V2"
    _mqtt_params = MappingProxyType(
        {"mid": InitParam(str, "map_id"), "subsets": InitParam(list)}
    )

    def __init__(self, map_id: str, subsets: list[MapSubsetEdit]) -> None:
        super().__init__({"mid": map_id, "subsets": subsets})

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        if self.handle(event_bus, response).state == HandlingState.SUCCESS:
            event_bus.request_refresh(CachedMapInfoEvent)


class RenameRoom(SetMapSetV2):
    """Rename a room and set its native category."""

    def __init__(
        self, map_id: str, room_id: int, name: str, subtype: str | int
    ) -> None:
        super().__init__(
            map_id,
            [
                {
                    "type": MapSetType.ROOMS.value,
                    "act": "rename",
                    "mssid": str(room_id),
                    "name": name,
                    "subtype": subtype,
                }
            ],
        )


class MergeRooms(SetMapSetV2):
    """Merge rooms in one native request."""

    def __init__(self, map_id: str, room_ids: list[int]) -> None:
        super().__init__(
            map_id,
            [
                {"type": MapSetType.ROOMS.value, "act": "merge", "mssid": str(room_id)}
                for room_id in room_ids
            ],
        )


class DivideRoom(SetMapSetV2):
    """Divide a room along a line in native map coordinates."""

    def __init__(
        self, map_id: str, room_id: int, line: tuple[int, int, int, int]
    ) -> None:
        x1, y1, x2, y2 = line
        super().__init__(
            map_id,
            [
                {
                    "type": MapSetType.ROOMS.value,
                    "act": "divide",
                    "mssid": str(room_id),
                    "value": f"{x1},{y1};{x2},{y2}",
                }
            ],
        )


class SetRestrictedZone(SetMapSetV2):
    """Add or modify a virtual wall or no-mop zone in native map coordinates."""

    def __init__(
        self,
        map_id: str,
        zone_type: MapSetType,
        coordinates: list[int],
        is_custom: str,
        zone_id: int | None = None,
    ) -> None:
        if zone_type not in (MapSetType.VIRTUAL_WALLS, MapSetType.NO_MOP_ZONES):
            msg = "Expected a virtual wall or no-mop zone"
            raise ValueError(msg)
        subset: MapSubsetEdit = {
            "type": zone_type.value,
            "act": "add" if zone_id is None else "mod",
            "value": "[" + ",".join(str(point) for point in coordinates) + "]",
            "isCustom": is_custom,
        }
        if zone_id is not None:
            subset["mssid"] = str(zone_id)
        super().__init__(map_id, [subset])


class DeleteRestrictedZone(SetMapSetV2):
    """Delete an identified virtual wall or no-mop zone."""

    def __init__(self, map_id: str, zone_type: MapSetType, zone_id: int) -> None:
        if zone_type not in (MapSetType.VIRTUAL_WALLS, MapSetType.NO_MOP_ZONES):
            msg = "Expected a virtual wall or no-mop zone"
            raise ValueError(msg)
        super().__init__(
            map_id, [{"type": zone_type.value, "act": "del", "mssid": str(zone_id)}]
        )


class SetRoomSequence(SetMapSetV2):
    """Set native cleaning order indexes (zero clears the index)."""

    def __init__(self, map_id: str, indexes: dict[int, int]) -> None:
        super().__init__(
            map_id,
            [
                {"type": "ar", "act": "mod", "mssid": str(room_id), "index": index}
                for room_id, index in indexes.items()
            ],
        )


class SetRoomMaterial(SetMapSetV2):
    """Set the native floor material and orientation code."""

    def __init__(self, map_id: str, room_id: int, material: str) -> None:
        super().__init__(
            map_id,
            [{"type": "ar", "act": "mod", "mssid": str(room_id), "material": material}],
        )


class SetPetAreas(SetMapSetV2):
    """Save room pet flags and rectangular pet zones in one native request."""

    def __init__(
        self,
        map_id: str,
        room_flags: dict[int, bool],
        zones: list[tuple[int | None, tuple[int, int, int, int]]],
        deleted: list[int],
    ) -> None:
        subsets: list[MapSubsetEdit] = [
            {"type": "ar", "act": "mod", "mssid": str(room_id), "pet": int(enabled)}
            for room_id, enabled in room_flags.items()
        ]
        for zone_id, coordinates in zones:
            subset: MapSubsetEdit = {
                "type": "pc",
                "act": "add" if zone_id is None else "mod",
                "value": "[" + ",".join(str(point) for point in coordinates) + "]",
            }
            if zone_id is not None:
                subset["mssid"] = str(zone_id)
            subsets.append(subset)
        subsets.extend(
            {"type": "pc", "act": "del", "mssid": str(zone_id)} for zone_id in deleted
        )
        super().__init__(map_id, subsets)


class SetCarpet(SetMapSetV2):
    """Add or edit a carpet using its native geometry and subtype."""

    def __init__(
        self,
        map_id: str,
        geometry: list[int],
        subtype: str,
        is_custom: str,
        carpet_id: int | None = None,
    ) -> None:
        subset: MapSubsetEdit = {
            "type": "ct",
            "act": "add" if carpet_id is None else "mod",
            "value": "[" + ",".join(str(value) for value in geometry) + "]",
            "subtype": subtype,
            "isCustom": is_custom,
        }
        if carpet_id is not None:
            subset["mssid"] = str(carpet_id)
        super().__init__(map_id, [subset])


class AddFullCarpet(SetMapSetV2):
    """Add a room carpet and replace selected partial carpets atomically."""

    def __init__(
        self,
        map_id: str,
        room_id: str | int,
        subtype: str,
        removed_carpets: list[int],
        replaced_carpet: int | None = None,
    ) -> None:
        subsets: list[MapSubsetEdit] = [
            {"type": "ct", "act": "del", "mssid": str(carpet_id)}
            for carpet_id in removed_carpets
        ]
        subsets.append(
            {
                "type": "fc",
                "act": "add",
                "id": room_id,
                "subtype": subtype,
                "isCustom": "1",
            }
        )
        if replaced_carpet is not None:
            subsets.append({"type": "ct", "act": "del", "mssid": str(replaced_carpet)})
        super().__init__(map_id, subsets)


class SetFullCarpet(SetMapSetV2):
    """Modify a room carpet and remove selected partial carpets atomically."""

    def __init__(
        self,
        map_id: str,
        room_id: str | int,
        subtype: str,
        is_custom: str,
        removed_carpets: list[int],
    ) -> None:
        subsets: list[MapSubsetEdit] = [
            {"type": "ct", "act": "del", "mssid": str(carpet_id)}
            for carpet_id in removed_carpets
        ]
        subsets.append(
            {
                "type": "fc",
                "act": "mod",
                "id": room_id,
                "subtype": subtype,
                "isCustom": is_custom,
            }
        )
        super().__init__(map_id, subsets)


class DeleteCarpet(SetMapSetV2):
    """Delete a partial carpet or a carpet assigned to a room."""

    def __init__(self, map_id: str, carpet_id: str | int, full: bool) -> None:
        subset: MapSubsetEdit
        if full:
            subset = {"type": "fc", "act": "del", "id": carpet_id}
        else:
            subset = {"type": "ct", "act": "del", "mssid": str(carpet_id)}
        super().__init__(map_id, [subset])


class StructuralFeature(TypedDict):
    """Native geometry and classification for a threshold, glass door or ramp."""

    value: str
    subtype: str | int
    angle: int
    isCustom: str


class SetStructuralFeature(SetMapSetV2):
    """Add or modify a threshold, glass door or ramp."""

    def __init__(
        self,
        map_id: str,
        kind: MapFeatureType,
        feature: StructuralFeature,
        feature_id: int | None = None,
    ) -> None:
        if kind not in (
            MapFeatureType.DOOR_SILL,
            MapFeatureType.GLASS_DOOR,
            MapFeatureType.RAMP,
        ):
            msg = "Expected a structural feature type"
            raise ValueError(msg)
        subset: MapSubsetEdit = {
            "type": kind.value,
            "act": "add" if feature_id is None else "mod",
            "value": feature["value"],
            "subtype": feature["subtype"],
            "angle": feature["angle"],
            "isCustom": feature["isCustom"],
        }
        if feature_id is not None:
            subset["mssid"] = str(feature_id)
        super().__init__(map_id, [subset])


class DeleteStructuralFeature(SetMapSetV2):
    """Delete an identified structural feature."""

    def __init__(self, map_id: str, kind: MapFeatureType, feature_id: int) -> None:
        if kind not in (
            MapFeatureType.DOOR_SILL,
            MapFeatureType.GLASS_DOOR,
            MapFeatureType.RAMP,
        ):
            msg = "Expected a structural feature type"
            raise ValueError(msg)
        super().__init__(
            map_id, [{"type": kind.value, "act": "del", "mssid": str(feature_id)}]
        )


class SetMapOutline(ExecuteCommand):
    """Replace the structural outline with native room/wall records."""

    NAME = "setMapInfo_V2"

    def __init__(self, map_id: str, rooms: list[str]) -> None:
        super().__init__({"mid": map_id, "type": "1", "info": ["1", *rooms]})


class RemoveRoom(SetMapSetV2):
    """Remove an area using the explicitly selected native removal mode."""

    def __init__(self, map_id: str, room_id: int, mode: int) -> None:
        if mode not in (0, 1):
            msg = "Expected native room removal mode 0 or 1"
            raise ValueError(msg)
        super().__init__(
            map_id, [{"type": "ar", "act": "del", "mssid": str(room_id), "value": mode}]
        )
