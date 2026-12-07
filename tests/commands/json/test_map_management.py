"""Map management and structural editing contracts."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from deebot_client.commands.json.clear_map import ClearBuildingMap
from deebot_client.commands.json.map import GetMapSetV2Paged
from deebot_client.commands.json.map.building import ReBuilding
from deebot_client.commands.json.map.cached_map_info import (
    BackupMap,
    DeleteMap,
    RenameMap,
    ReplaceMap,
    RestoreMap,
    RotateMap,
    SaveMap,
    SelectMap,
    SetCachedMapInfo,
)
from deebot_client.commands.json.map.edit import (
    DeleteStructuralFeature,
    RemoveRoom,
    SetMapOutline,
    SetStructuralFeature,
)
from deebot_client.commands.json.map.realtime_areas import GetRealtimeAreas
from deebot_client.events.map import (
    MapFeatureType,
    MapSetV2DetailsEvent,
    RealtimeAreasEvent,
)
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_execute_command

if TYPE_CHECKING:
    from deebot_client.commands.json.common import ExecuteCommand


@pytest.mark.parametrize(
    ("command", "args"),
    [
        (RenameMap("42", "Maison"), {"act": "mod", "mid": "42", "name": "Maison"}),
        (RotateMap("42", 90), {"act": "rotate", "mid": "42", "angle": 90}),
        (SelectMap("42"), {"act": "userchangemap", "mid": "42", "userUsing": 1}),
        (BackupMap("42"), {"act": "backup", "mid": "42"}),
        (RestoreMap("42", "43"), {"act": "restore", "mid": "42", "reMid": "43"}),
        (
            ReplaceMap("42", "43", "17"),
            {"act": "replace", "mid": "42", "reMid": "43", "msgid": "17"},
        ),
        (SaveMap("42"), {"act": "save", "mid": "42"}),
        (
            SaveMap("42", {"blockFallDetection": 1}),
            {"act": "save", "mid": "42", "userSetting": {"blockFallDetection": 1}},
        ),
        (DeleteMap("42"), {"act": "del", "mid": "42"}),
        (ClearBuildingMap("42"), {"type": "all", "mid": "42"}),
        (
            SetMapOutline("42", ["9;0,0,1;100,100,2"]),
            {"mid": "42", "type": "1", "info": ["1", "9;0,0,1;100,100,2"]},
        ),
    ],
)
async def test_map_management(command: ExecuteCommand, args: dict[str, Any]) -> None:
    await assert_execute_command(command, args)


def test_cached_map_mqtt() -> None:
    assert SetCachedMapInfo.create_from_mqtt(
        b'{"body":{"data":{"act":"restore","mid":"42","reMid":"43"}}}'
    ) == RestoreMap("42", "43")


@pytest.mark.parametrize("mode", [0, 1])
async def test_remove_room(mode: int) -> None:
    await assert_execute_command(
        RemoveRoom("42", 9, mode),
        {
            "mid": "42",
            "subsets": [{"type": "ar", "act": "del", "mssid": "9", "value": mode}],
        },
    )


@pytest.mark.parametrize(
    "kind", [MapFeatureType.DOOR_SILL, MapFeatureType.GLASS_DOOR, MapFeatureType.RAMP]
)
@pytest.mark.parametrize("feature_id", [None, 7])
async def test_structural_edit(kind: MapFeatureType, feature_id: int | None) -> None:
    feature = {"value": "[0,0,100,200]", "subtype": "1", "angle": 90, "isCustom": "1"}
    payload = {
        "type": kind.value,
        "act": "add" if feature_id is None else "mod",
        **feature,
    }
    if feature_id is not None:
        payload["mssid"] = str(feature_id)
    await assert_execute_command(
        SetStructuralFeature(
            "42",
            kind,
            {"value": "[0,0,100,200]", "subtype": "1", "angle": 90, "isCustom": "1"},
            feature_id,
        ),
        {"mid": "42", "subsets": [payload]},
    )


@pytest.mark.parametrize(
    "kind", [MapFeatureType.DOOR_SILL, MapFeatureType.GLASS_DOOR, MapFeatureType.RAMP]
)
async def test_structural_delete(kind: MapFeatureType) -> None:
    await assert_execute_command(
        DeleteStructuralFeature("42", kind, 7),
        {"mid": "42", "subsets": [{"type": kind.value, "act": "del", "mssid": "7"}]},
    )


@pytest.mark.parametrize(
    "kind",
    [
        MapFeatureType.DOOR_SILL,
        MapFeatureType.GLASS_DOOR,
        MapFeatureType.RAMP,
        MapFeatureType.LOW_SPACE,
    ],
)
async def test_structural_read(kind: MapFeatureType) -> None:
    command = GetMapSetV2Paged("42", kind)
    assert command._args == {"mid": "42", "type": kind.value}
    response, firmware = get_request_json(
        get_success_body(
            {"mid": "42", "type": kind.value, "infoSize": 0, "subsets": ""}
        )
    )
    await assert_command(
        command,
        response,
        (firmware, MapSetV2DetailsEvent("42", kind, [])),
        device_class="298z64",
    )


@pytest.mark.parametrize(
    ("info", "expected"),
    [
        (["9;0,0;100,100", ["10;1,1;10,10"]], ["9;0,0;100,100", "10;1,1;10,10"]),
        ([], []),
        ("", []),
    ],
)
async def test_realtime_areas(info: Any, expected: list[str]) -> None:
    response, firmware = get_request_json(get_success_body({"mid": "42", "info": info}))
    await assert_command(
        GetRealtimeAreas("42"),
        response,
        (firmware, RealtimeAreasEvent("42", expected)),
        device_class="298z64",
    )


async def test_realtime_areas_compressed() -> None:
    response, firmware = get_request_json(
        get_success_body(
            {
                "mid": "42",
                "info": "KLUv/SAiEQEAWyI5OzAsMDsxMDAsMTAwIixbIjEwOzEsMTsxMCwxMCJdXQ==",
                "infoSize": 34,
            }
        )
    )
    await assert_command(
        GetRealtimeAreas("42"),
        response,
        (firmware, RealtimeAreasEvent("42", ["9;0,0;100,100", "10;1,1;10,10"])),
        device_class="298z64",
    )


@pytest.mark.parametrize("map_id", ["", "0"])
def test_rebuild_requires_map_id(map_id: str) -> None:
    with pytest.raises(ValueError, match="map identifier"):
        ReBuilding(map_id)
