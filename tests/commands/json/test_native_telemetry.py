"""Tests for native operation telemetry."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from deebot_client.commands.json.error import CloseReminders, GetReminder
from deebot_client.commands.json.map.ai_map import GetAIMapV2
from deebot_client.commands.json.sleep import GetSleep
from deebot_client.commands.json.stats import (
    GetStats,
    GetTotalStats,
    GetWorkProgressReport,
)
from deebot_client.events import (
    ReminderEvent,
    SleepEvent,
    StatsEvent,
    TotalStatsEvent,
    WorkProgressEvent,
)
from deebot_client.events.map import AIMapEvent
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_execute_command

if TYPE_CHECKING:
    from deebot_client.command import Command
    from deebot_client.events import Event


@pytest.mark.parametrize(
    ("command", "payload", "event"),
    [
        (
            GetWorkProgressReport(),
            {"clean": 50, "wash": 20, "dry": 0},
            WorkProgressEvent(50, 20, 0),
        ),
        (GetWorkProgressReport(), {"wash": 100}, WorkProgressEvent(None, 100, None)),
        (GetSleep(), {"enable": 0}, SleepEvent(False)),
        (GetSleep(), {"enable": 1}, SleepEvent(True)),
        (GetReminder(), {"code": [2, 5, 6]}, ReminderEvent((2, 5, 6))),
        (GetReminder(), {"code": []}, ReminderEvent(())),
        (
            GetStats(),
            {"area": 13, "time": 1320, "type": "", "stopReason": "0-0-0"},
            StatsEvent(13, 1320, ""),
        ),
        (
            GetTotalStats(),
            {"area": 83, "time": 9960, "count": 11},
            TotalStatsEvent(83, 9960, 11),
        ),
    ],
)
async def test_native_telemetry(
    command: Command, payload: dict[str, Any], event: Event
) -> None:
    response, firmware = get_request_json(get_success_body(payload))
    await assert_command(command, response, (firmware, event), device_class="298z64")


@pytest.mark.parametrize(
    "points",
    [
        [],
        [
            {"pid": 7, "type": 10, "status": 0},
            {"pid": 8, "type": 11, "status": 2},
            {"pid": 9, "type": 5, "status": 0},
        ],
    ],
)
async def test_ai_map_native(points: list[dict[str, Any]]) -> None:
    data = {"mid": "42", "cid": "17", "pointValue": points}
    response, firmware = get_request_json(get_success_body(data))
    await assert_command(
        GetAIMapV2(),
        response,
        (firmware, AIMapEvent("42", "17", points)),
        device_class="298z64",
    )


@pytest.mark.parametrize("codes", [[4], [2, 3]])
async def test_close_reminders(codes: list[int]) -> None:
    await assert_execute_command(CloseReminders(codes), {"act": "close", "code": codes})


def test_close_reminders_mqtt() -> None:
    assert CloseReminders.create_from_mqtt(
        b'{"body":{"data":{"act":"close","code":[2,3]}}}'
    ) == CloseReminders([2, 3])
