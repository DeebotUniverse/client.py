"""Native map editing payload tests."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any
from unittest.mock import Mock

import pytest

from deebot_client.commands.json.map.edit import (
    DeleteRestrictedZone,
    DivideRoom,
    MergeRooms,
    RenameRoom,
    SetMapSetV2,
    SetRestrictedZone,
)
from deebot_client.event_bus import EventBus
from deebot_client.events import CachedMapInfoEvent, MapSetType

from . import assert_execute_command

if TYPE_CHECKING:
    from deebot_client.commands.json.common import ExecuteCommand


@pytest.mark.parametrize(
    ("command", "subsets"),
    [
        (
            RenameRoom("42", 9, "Cuisine", 5),
            [
                {
                    "type": "ar",
                    "act": "rename",
                    "mssid": "9",
                    "name": "Cuisine",
                    "subtype": 5,
                }
            ],
        ),
        (
            MergeRooms("42", [9, 10]),
            [
                {"type": "ar", "act": "merge", "mssid": "9"},
                {"type": "ar", "act": "merge", "mssid": "10"},
            ],
        ),
        (
            DivideRoom("42", 9, (-100, 200, 300, 400)),
            [
                {
                    "type": "ar",
                    "act": "divide",
                    "mssid": "9",
                    "value": "-100,200;300,400",
                }
            ],
        ),
        (
            SetRestrictedZone(
                "42", MapSetType.VIRTUAL_WALLS, [-100, 200, 300, 400], "1"
            ),
            [
                {
                    "type": "vw",
                    "act": "add",
                    "value": "[-100,200,300,400]",
                    "isCustom": "1",
                }
            ],
        ),
        (
            SetRestrictedZone(
                "42", MapSetType.NO_MOP_ZONES, [0, 0, 100, 0, 100, 200, 0, 200], "1", 7
            ),
            [
                {
                    "type": "mw",
                    "act": "mod",
                    "mssid": "7",
                    "value": "[0,0,100,0,100,200,0,200]",
                    "isCustom": "1",
                }
            ],
        ),
        (
            DeleteRestrictedZone("42", MapSetType.NO_MOP_ZONES, 7),
            [{"type": "mw", "act": "del", "mssid": "7"}],
        ),
    ],
)
async def test_map_edits(
    command: ExecuteCommand, subsets: list[dict[str, Any]]
) -> None:
    await assert_execute_command(command, {"mid": "42", "subsets": subsets})


@pytest.mark.parametrize("code", [0, 500])
def test_map_edit_mqtt(code: int) -> None:
    command = SetMapSetV2.create_from_mqtt(
        b'{"body":{"data":{"mid":"42","subsets":[{"type":"ar","act":"merge","mssid":"9"},{"type":"ar","act":"merge","mssid":"10"}]}}}'
    )
    assert command == MergeRooms("42", [9, 10])
    bus = Mock(spec_set=EventBus)
    command.handle_mqtt_p2p(bus, f'{{"body":{{"code":{code}}}}}')
    if code == 0:
        bus.request_refresh.assert_called_once_with(CachedMapInfoEvent)
    else:
        bus.request_refresh.assert_not_called()
