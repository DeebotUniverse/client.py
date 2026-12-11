"""Native map feature contracts for the T90S."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from deebot_client.commands.json.map import GetMapSetV2Paged
from deebot_client.commands.json.map.edit import (
    AddFullCarpet,
    DeleteCarpet,
    SetCarpet,
    SetFullCarpet,
    SetPetAreas,
    SetRoomMaterial,
    SetRoomSequence,
)
from deebot_client.commands.json.map.furniture import (
    DeleteFurniture,
    GetFurnitureInfoV2,
    SetFurniture,
)
from deebot_client.events import MapSetType, RoomsEvent
from deebot_client.events.map import (
    FurnitureEvent,
    MapFeatureType,
    MapSetV2DetailsEvent,
)
from deebot_client.models import Room
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_execute_command

if TYPE_CHECKING:
    from deebot_client.commands.json.common import ExecuteCommand


@pytest.mark.parametrize(
    ("command", "subsets"),
    [
        (
            SetRoomSequence("42", {9: 2, 10: 1, 11: 0}),
            [
                {"type": "ar", "act": "mod", "mssid": "9", "index": 2},
                {"type": "ar", "act": "mod", "mssid": "10", "index": 1},
                {"type": "ar", "act": "mod", "mssid": "11", "index": 0},
            ],
        ),
        (
            SetRoomMaterial("42", 9, "2-1"),
            [
                {"type": "ar", "act": "mod", "mssid": "9", "material": "2-1"},
            ],
        ),
        (
            SetPetAreas(
                "42",
                {9: True, 10: False},
                [(None, (-100, 200, 300, 400)), (7, (0, 0, 100, 200))],
                [8],
            ),
            [
                {"type": "ar", "act": "mod", "mssid": "9", "pet": 1},
                {"type": "ar", "act": "mod", "mssid": "10", "pet": 0},
                {"type": "pc", "act": "add", "value": "[-100,200,300,400]"},
                {"type": "pc", "act": "mod", "mssid": "7", "value": "[0,0,100,200]"},
                {"type": "pc", "act": "del", "mssid": "8"},
            ],
        ),
        (
            SetCarpet("42", [0, 0, 100, 200], "1", "1"),
            [
                {
                    "type": "ct",
                    "act": "add",
                    "subtype": "1",
                    "value": "[0,0,100,200]",
                    "isCustom": "1",
                },
            ],
        ),
        (
            SetCarpet("42", [0, 0, 100, 200], "2", "0", 8),
            [
                {
                    "type": "ct",
                    "act": "mod",
                    "mssid": "8",
                    "subtype": "2",
                    "value": "[0,0,100,200]",
                    "isCustom": "0",
                },
            ],
        ),
        (
            AddFullCarpet("42", "9", "1", [8], 7),
            [
                {"type": "ct", "act": "del", "mssid": "8"},
                {
                    "type": "fc",
                    "act": "add",
                    "id": "9",
                    "subtype": "1",
                    "isCustom": "1",
                },
                {"type": "ct", "act": "del", "mssid": "7"},
            ],
        ),
        (
            SetFullCarpet("42", "9", "2", "0", [8]),
            [
                {"type": "ct", "act": "del", "mssid": "8"},
                {
                    "type": "fc",
                    "act": "mod",
                    "id": "9",
                    "subtype": "2",
                    "isCustom": "0",
                },
            ],
        ),
        (DeleteCarpet("42", 8, False), [{"type": "ct", "act": "del", "mssid": "8"}]),
        (DeleteCarpet("42", "9", True), [{"type": "fc", "act": "del", "id": "9"}]),
    ],
)
async def test_feature_edits(
    command: ExecuteCommand, subsets: list[dict[str, Any]]
) -> None:
    await assert_execute_command(command, {"mid": "42", "subsets": subsets})


@pytest.mark.parametrize("add", [True, False])
async def test_furniture_edit(add: bool) -> None:
    content = "0,0;100,0;100,200;0,200;1"
    info = "1_2,0,90,0,1,0"
    await assert_execute_command(
        SetFurniture("42", 7, content, info, add),
        {
            "mid": "42",
            "info": [
                {
                    "act": "add" if add else "mod",
                    "fid": 7,
                    "content": content,
                    "info": info,
                }
            ],
        },
    )


async def test_delete_furniture() -> None:
    await assert_execute_command(
        DeleteFurniture("42", 7), {"mid": "42", "info": [{"act": "del", "fid": 7}]}
    )


async def test_get_furniture() -> None:
    info = [
        {
            "fid": 7,
            "type": 1,
            "content": "0,0;100,0;100,200;0,200;1",
            "info": "1_2,0,90,0,1,0",
        }
    ]
    response, firmware = get_request_json(get_success_body({"mid": "42", "info": info}))
    await assert_command(
        GetFurnitureInfoV2("42"),
        response,
        (firmware, FurnitureEvent("42", info)),
        device_class="298z64",
    )


@pytest.mark.parametrize(
    ("kind", "page"),
    [
        (MapFeatureType.PET_AREA, {"count": 10, "start": 0}),
        (MapFeatureType.CARPET, {}),
        (MapFeatureType.FULL_CARPET, {}),
    ],
)
async def test_feature_empty(kind: MapFeatureType, page: dict[str, int]) -> None:
    command = GetMapSetV2Paged("42", kind)
    assert command._args == {"mid": "42", "type": kind.value, **page}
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


async def test_room_details() -> None:
    rows = [
        [
            "9",
            "Cuisine",
            "5",
            "10",
            "1",
            "-100",
            "200",
            "1-1-20",
            "settingName1",
            "2-1",
            "0",
            "1",
            "0",
            "0",
        ]
    ]
    response, firmware = get_request_json(
        get_success_body(
            {
                "mid": "42",
                "type": MapSetType.ROOMS.value,
                "infoSize": 89,
                "subsets": "KLUv/SBZZQIAhANbWyI5IiwiQ3Vpc2luZSIsIjUiLCIxMCIsIi0xMDIxLTEtMnNldHRpbmdOYW1lMi0wIiwiMCJdXQcAVhFICYxUeJmhKcdcDIZVxA==",
            }
        )
    )
    await assert_command(
        GetMapSetV2Paged("42", MapSetType.ROOMS),
        response,
        (
            firmware,
            MapSetV2DetailsEvent("42", MapSetType.ROOMS, rows),
            RoomsEvent("42", [Room("Cuisine", 9, "")]),
        ),
        device_class="298z64",
    )


async def test_pet_details() -> None:
    rows = [["7", "-100", "200", "300", "400"]]
    response, firmware = get_request_json(
        get_success_body(
            {
                "mid": "42",
                "type": MapFeatureType.PET_AREA.value,
                "infoSize": 32,
                "subsets": "KLUv/SAgAQEAW1siNyIsIi0xMDAiLCIyMDAiLCIzMDAiLCI0MDAiXV0=",
            }
        )
    )
    await assert_command(
        GetMapSetV2Paged("42", MapFeatureType.PET_AREA),
        response,
        (firmware, MapSetV2DetailsEvent("42", MapFeatureType.PET_AREA, rows)),
        device_class="298z64",
    )


async def test_carpet_details() -> None:
    rows = [["8", "1", "0", "0", "100", "200"]]
    response, firmware = get_request_json(
        get_success_body(
            {
                "mid": "42",
                "type": MapFeatureType.CARPET.value,
                "infoSize": 31,
                "subsets": "KLUv/SAf5QAAoFtbIjgiLCIxIiwiMDEwMjAwIl1dAgAtAZ+5JA==",
            }
        )
    )
    await assert_command(
        GetMapSetV2Paged("42", MapFeatureType.CARPET),
        response,
        (firmware, MapSetV2DetailsEvent("42", MapFeatureType.CARPET, rows)),
        device_class="298z64",
    )
