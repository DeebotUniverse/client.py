"""Native scenarios and task queue contracts."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from deebot_client.commands.json.clean_task_queue import GetCleanTaskQueue
from deebot_client.commands.json.map.cached_map_info import ResolveMapExpansion
from deebot_client.commands.json.quick_command import (
    CleanQuickCommand,
    DeleteQuickCommand,
    GetQuickCommand,
    QuickCleanTarget,
    QuickCommandDefinition,
    SaveQuickCommand,
    SetQuickCommand,
    SortQuickCommands,
)
from deebot_client.events import CleanTaskQueueEvent, QuickCommandEvent
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_execute_command

if TYPE_CHECKING:
    from deebot_client.commands.json.common import ExecuteCommand


@pytest.mark.parametrize("qcid", ["", "17"])
async def test_save_quick_command(qcid: str) -> None:
    definition = QuickCommandDefinition(
        "Cuisine",
        "icon_clean",
        [
            QuickCleanTarget("1", "9", "", 2, 3, 25, 2, 1, 1),
            QuickCleanTarget("2", "7", "", 1, 2, 15, 1, 0),
            QuickCleanTarget("3", "null", "300:400:-100:200", 1, 2, 20, 2, 0),
            QuickCleanTarget("5", "8", "", 1, 3, "", 1, ""),
        ],
    )
    await assert_execute_command(
        SaveQuickCommand("42", definition, qcid),
        {
            "act": "mod" if qcid else "add",
            "mid": "42",
            "qcid": qcid,
            "type": 1,
            "name": "Cuisine",
            "icon": "icon_clean",
            "sched": [],
            "content": "1,9,,2,3,25,2,1,1;2,7,,1,2,15,1,0,0;3,null,300:400:-100:200,1,2,20,2,0,0;5,8,,1,3,,1,,0",
        },
    )


@pytest.mark.parametrize(
    ("command", "args"),
    [
        (DeleteQuickCommand("42", "17"), {"act": "del", "mid": "42", "qcid": "17"}),
        (DeleteQuickCommand("0", "17,18"), {"act": "del", "mid": "0", "qcid": "17,18"}),
        (
            SortQuickCommands("42", ["18", "17"]),
            {"act": "mod", "mid": "42", "sort": "18,17"},
        ),
        (
            CleanQuickCommand("17"),
            {"act": "start", "content": {"type": "qcClean", "value": "17"}},
        ),
        (
            ResolveMapExpansion("42", "43", True),
            {"act": "replace", "mid": "42", "reMid": "43"},
        ),
        (
            ResolveMapExpansion("42", "43", False),
            {"act": "del", "mid": "42", "reMid": "43"},
        ),
    ],
)
async def test_quick_command_operations(
    command: ExecuteCommand, args: dict[str, Any]
) -> None:
    await assert_execute_command(command, args)


async def test_get_quick_commands() -> None:
    maps = [
        {
            "mid": "42",
            "array": [
                {
                    "qcid": "17",
                    "name": "Cuisine",
                    "content": "1,9,,2,3,25,2,1,1",
                    "type": 1,
                }
            ],
            "sort": "17",
            "supportBatchDel": 1,
        }
    ]
    command = GetQuickCommand()
    assert command._args == {"type": "1,2"}
    response, firmware = get_request_json(get_success_body(maps))
    await assert_command(
        command, response, (firmware, QuickCommandEvent(maps)), device_class="298z64"
    )


def test_quick_command_mqtt() -> None:
    assert SetQuickCommand.create_from_mqtt(
        b'{"body":{"data":{"act":"del","mid":"42","qcid":"17"}}}'
    ) == DeleteQuickCommand("42", "17")


async def test_empty_task_queue() -> None:
    response, firmware = get_request_json(get_success_body({"infoSize": 2, "info": ""}))
    await assert_command(
        GetCleanTaskQueue(),
        response,
        (firmware, CleanTaskQueueEvent([])),
        device_class="298z64",
    )


async def test_task_queue_order() -> None:
    response, firmware = get_request_json(
        get_success_body(
            {
                "infoSize": 69,
                "info": "KLUv/SBF5QEANANbeyJpZCI6IjE3IiwiY29udGVudCI6W3sib3JkZXIiOjIsInN0YXRlIjoxfSwxM31dfV0CAKCIZjHL",
            }
        )
    )
    await assert_command(
        GetCleanTaskQueue(),
        response,
        (
            firmware,
            CleanTaskQueueEvent(
                [
                    {
                        "id": "17",
                        "content": [{"order": 1, "state": 3}, {"order": 2, "state": 1}],
                    }
                ]
            ),
        ),
        device_class="298z64",
    )
