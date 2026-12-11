"""Native patrol points, movement and video state contracts."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from deebot_client.commands.json.map.points import (
    AddMapPoints,
    DeleteMapPoints,
    GetMapPoint,
    GoToMapPoint,
    ModifyMapPoints,
    SetMapPoint,
)
from deebot_client.commands.json.move import Move, MoveDirection
from deebot_client.commands.json.video import (
    GetAudioCallState,
    GetLiveLaunchPwdState,
    SetAudioCallState,
)
from deebot_client.events import AudioCallEvent, LiveLaunchPwdStateEvent
from deebot_client.events.map import MapPointEvent
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_execute_command

if TYPE_CHECKING:
    from deebot_client.command import Command
    from deebot_client.commands.json.common import ExecuteCommand
    from deebot_client.events import Event


@pytest.mark.parametrize(
    ("command", "args"),
    [
        (
            AddMapPoints("42", [(-100, 200), (300, -400)]),
            {
                "mid": "42",
                "act": "add",
                "pointValue": [{"x": -100, "y": 200}, {"x": 300, "y": -400}],
            },
        ),
        (
            ModifyMapPoints("42", [(7, -100, 200)]),
            {
                "mid": "42",
                "act": "mod",
                "pointValue": [{"pid": 7, "x": -100, "y": 200}],
            },
        ),
        (
            DeleteMapPoints("42", [7, "8"]),
            {"mid": "42", "act": "del", "pointValue": [{"pid": 7}, {"pid": "8"}]},
        ),
        (
            GoToMapPoint(-100, 200),
            {
                "act": "start",
                "content": {"type": "mapPoint", "value": "-100,200"},
                "router": "plan",
            },
        ),
        (Move(MoveDirection.FORWARD), {"act": "forward", "a": 0}),
        (Move(MoveDirection.BACKWARD), {"act": "backward", "a": 0}),
        (Move(MoveDirection.LEFT), {"act": "turnLeft", "a": 105}),
        (Move(MoveDirection.RIGHT), {"act": "turnRight", "a": 105}),
        (Move(MoveDirection.STOP), {"act": "stop"}),
        (SetAudioCallState(True, "session"), {"state": 1, "clientId": "session"}),
        (SetAudioCallState(False, "session"), {"state": 0, "clientId": "session"}),
    ],
)
async def test_native_video_operations(
    command: ExecuteCommand, args: dict[str, Any]
) -> None:
    await assert_execute_command(command, args)


@pytest.mark.parametrize(
    ("command", "data", "event"),
    [
        (GetMapPoint("42"), {"mid": "42", "pointValue": []}, MapPointEvent("42", [])),
        (
            GetMapPoint("42"),
            {"mid": "42", "pointValue": [{"pid": 7, "x": -100, "y": 200}]},
            MapPointEvent("42", [{"pid": 7, "x": -100, "y": 200}]),
        ),
        (GetAudioCallState(), {"state": 0}, AudioCallEvent(0, None)),
        (
            GetAudioCallState(),
            {"state": 1, "clientId": "session"},
            AudioCallEvent(1, "session"),
        ),
        (
            GetLiveLaunchPwdState(),
            {"enable": 3, "state": 1, "hasPwd": 1},
            LiveLaunchPwdStateEvent(3, 1, 1),
        ),
    ],
)
async def test_native_video_reads(
    command: Command, data: dict[str, Any], event: Event
) -> None:
    response, firmware = get_request_json(get_success_body(data))
    await assert_command(command, response, (firmware, event), device_class="298z64")


def test_native_map_point_mqtt() -> None:
    assert SetMapPoint.create_from_mqtt(
        b'{"body":{"data":{"mid":"42","act":"del","pointValue":[{"pid":7}]}}}'
    ) == DeleteMapPoints("42", [7])
