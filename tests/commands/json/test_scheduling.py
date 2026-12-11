"""Native task mutations and schedule contracts."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from deebot_client.commands.json.block import GetBlock, SetBlock
from deebot_client.commands.json.clean_task_queue import (
    AdjustCleanTask,
    CleanTaskAction,
    DeleteCleanTask,
    InsertCleanTasks,
)
from deebot_client.commands.json.schedule import (
    DeleteSchedule,
    GetNextSchedule,
    GetSchedule,
    SaveSchedule,
    ScheduleDefinition,
    SetSchedule,
    SetScheduleEnabled,
    SkipScheduleOnce,
)
from deebot_client.commands.json.time_zone import GetTimeZone, SetTimeZone
from deebot_client.events import (
    NextScheduleEvent,
    QuietHoursEvent,
    ScheduleEvent,
    TimeZoneEvent,
)
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_execute_command

if TYPE_CHECKING:
    from deebot_client.command import Command
    from deebot_client.events import Event


def _operation(data: dict[str, Any]) -> dict[str, Any]:
    return {"params": [{"intent": "update", "agent": [data]}]}


@pytest.mark.parametrize("position", [0, 1])
async def test_insert_task(position: int) -> None:
    tasks = [
        {
            "task_id": 7,
            "task_area": {
                "map_id": 42,
                "area_type": 1,
                "contour": [
                    {"x": 300, "y": 400, "z": 0},
                    {"x": -100, "y": 200, "z": 0},
                ],
            },
            "parameter": {
                "clean_para": {
                    "mode": 255,
                    "water_volume": 255,
                    "suction": 255,
                    "efficiency": 255,
                    "cycle": 255,
                }
            },
        }
    ]
    await assert_execute_command(
        InsertCleanTasks(9, position, tasks),
        _operation(
            {
                "operation_type": "insert",
                "task_id": 9,
                "insert_position": position,
                "content": tasks,
            }
        ),
    )


async def test_delete_task() -> None:
    await assert_execute_command(
        DeleteCleanTask(9), _operation({"operation_type": "delete", "task_id": 9})
    )


async def test_adjust_task() -> None:
    task: dict[str, Any] = {
        "task_id": 9,
        "order": 2,
        "type": 1,
        "task_area": {"map_id": 42, "id": 7},
        "parameter": {
            "clean_para": {"mode": 0, "cycle": 1},
            "station_para": {"need_dry": 0},
        },
    }
    params = {"mode": 1, "cycle": 2, "suction": 3, "water_volume": 25, "efficiency": 1}
    await assert_execute_command(
        AdjustCleanTask(task, params),
        _operation(
            {
                "operation_type": "adjust_parameter",
                "task_id": 9,
                "content": {
                    **task,
                    "parameter": {**task["parameter"], "clean_para": params},
                },
            }
        ),
    )
    assert task["parameter"]["clean_para"] == {"mode": 0, "cycle": 1}


@pytest.mark.parametrize(
    ("sid", "repeat", "content", "json_str"),
    [
        (
            None,
            "0000000",
            {"type": "auto", "cleanset": "1,2,30,0,0"},
            '{"router":"plan","content":{"type":"auto","cleanset":"1,2,30,0,0"}}',
        ),
        (
            "17",
            "1010101",
            {"type": "spotArea", "value": "9,10", "cleanset": "2,3,25,1,0"},
            '{"router":"plan","content":{"type":"spotArea","value":"9,10","cleanset":"2,3,25,1,0"}}',
        ),
        (
            18,
            "1111111",
            {"type": "qcClean", "value": "7"},
            '{"router":"plan","content":{"type":"qcClean","value":"7"}}',
        ),
    ],
)
async def test_save_schedule(
    sid: str | int | None, repeat: str, content: dict[str, Any], json_str: str
) -> None:
    definition = ScheduleDefinition(9, 15, repeat, content, "42", "Cuisine")
    data: dict[str, Any] = {
        "enable": 1,
        "act": "add" if sid is None else "mod",
        "hour": 9,
        "minute": 15,
        "repeat": repeat,
        "mid": "42",
        "content": {"name": "clean", "jsonStr": json_str},
    }
    if sid is not None:
        data["sid"] = sid
    if content["type"] == "qcClean":
        data["name"] = "Cuisine"
    await assert_execute_command(SaveSchedule(definition, sid), data)


@pytest.mark.parametrize("enable", [True, False])
async def test_enable_schedule(enable: bool) -> None:
    source = {
        "sid": "17",
        "enable": 1,
        "hour": 9,
        "minute": 15,
        "repeat": "1111111",
        "mid": "42",
        "content": {"name": "clean", "jsonStr": "{}"},
        "state": 0,
    }
    await assert_execute_command(
        SetScheduleEnabled(source, enable),
        {**source, "act": "mod", "enable": int(enable)},
    )
    assert source["enable"] == 1


async def test_delete_schedule() -> None:
    await assert_execute_command(DeleteSchedule("17"), {"act": "del", "sid": "17"})


@pytest.mark.parametrize(
    ("command", "data", "event"),
    [
        (GetSchedule(), [], ScheduleEvent([])),
        (
            GetSchedule(),
            [{"sid": 7, "enable": 1}],
            ScheduleEvent([{"sid": 7, "enable": 1}]),
        ),
        (
            GetNextSchedule(),
            [{"sid": 7, "hour": 9, "minute": 15}],
            NextScheduleEvent([{"sid": 7, "hour": 9, "minute": 15}]),
        ),
        (
            GetBlock(),
            {"enable": 0, "start": "22:0", "end": "8:0"},
            QuietHoursEvent(False, "22:0", "8:0"),
        ),
        (
            GetTimeZone(),
            {"code": "Europe/Paris", "isReset": 0, "tzm": 60},
            TimeZoneEvent("Europe/Paris", 60, False),
        ),
    ],
)
async def test_planning_read(command: Command, data: Any, event: Event) -> None:
    response, firmware = get_request_json(get_success_body(data))
    response["resp"]["body"]["data"] = data
    await assert_command(command, response, (firmware, event), device_class="298z64")


async def test_set_block() -> None:
    await assert_execute_command(
        SetBlock(True, "22:15", "8:0"), {"enable": 1, "start": "22:15", "end": "8:0"}
    )


async def test_set_timezone() -> None:
    await assert_execute_command(SetTimeZone("Europe/Paris"), {"code": "Europe/Paris"})


def test_native_mqtt_actions() -> None:
    assert CleanTaskAction.create_from_mqtt(
        b'{"body":{"data":{"params":[{"intent":"update","agent":[{"operation_type":"delete","task_id":9}]}]}}}'
    ) == DeleteCleanTask(9)
    assert SetSchedule.create_from_mqtt(
        b'{"body":{"data":{"act":"del","sid":"17"}}}'
    ) == DeleteSchedule("17")


async def test_ai_schedule() -> None:
    definition = ScheduleDefinition(
        9,
        15,
        "1010101",
        {"type": "aiQcClean", "value": "7"},
        map_id="42",
        send_type=1,
        send_ts=1796500000000,
    )
    await assert_execute_command(
        SaveSchedule(definition, "17"),
        {
            "enable": 1,
            "repeat": "1010101",
            "act": "mod",
            "hour": 9,
            "minute": 15,
            "sid": "17",
            "mid": "42",
            "sendType": 1,
            "sendTs": 1796500000000,
            "content": {
                "name": "clean",
                "jsonStr": '{"router":"plan","content":{"type":"aiQcClean","value":"7"}}',
            },
        },
    )


@pytest.mark.parametrize("repeat", ["0000000", "", None, 1])
def test_skip_requires_recurrence(repeat: str | int | None) -> None:
    with pytest.raises(ValueError, match="recurring"):
        SkipScheduleOnce({"sid": "42", "repeat": repeat})
