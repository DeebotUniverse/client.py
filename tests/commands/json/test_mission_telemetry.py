"""Native mission telemetry contracts."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from deebot_client.commands.json.clean import GetCleanInfoV2
from deebot_client.commands.json.continuous_cleaning import GetBreakPointStatus
from deebot_client.commands.json.map.robot_state import GetRobotState
from deebot_client.commands.json.pos import GetMopPos
from deebot_client.events import BreakPointStatusEvent, CleanInfoEvent
from deebot_client.events.map import MopPositionEvent, RobotMapStateEvent
from tests.helpers import get_request_json, get_success_body

from . import assert_command

if TYPE_CHECKING:
    from deebot_client.command import Command
    from deebot_client.events import Event


@pytest.mark.parametrize(
    "kind", ["qcClean", "mapPoint", "patrol", "quickBuilding", "freeClean"]
)
async def test_clean_info_native(kind: str) -> None:
    data = {
        "state": "clean",
        "cleanState": {
            "motionState": "working",
            "content": {"type": kind, "value": "17"},
        },
    }
    response, firmware = get_request_json(get_success_body(data))
    await assert_command(
        GetCleanInfoV2(),
        response,
        (firmware, CleanInfoEvent(data)),
        device_class="298z64",
    )


@pytest.mark.parametrize("status", [0, 2])
async def test_breakpoint_status(status: int) -> None:
    response, firmware = get_request_json(get_success_body({"status": status}))
    await assert_command(
        GetBreakPointStatus(),
        response,
        (firmware, BreakPointStatusEvent(status)),
        device_class="298z64",
    )


@pytest.mark.parametrize(
    ("command", "data", "event"),
    [
        (
            GetRobotState(),
            {
                "mid": "42",
                "expandMid": "0",
                "isExpanding": 0,
                "isRealCleaning": 0,
                "isRelocating": 0,
                "mapState": "built",
                "prevMidRelocating": "0",
            },
            RobotMapStateEvent(
                {
                    "mid": "42",
                    "expandMid": "0",
                    "isExpanding": 0,
                    "isRealCleaning": 0,
                    "isRelocating": 0,
                    "mapState": "built",
                    "prevMidRelocating": "0",
                }
            ),
        ),
        (
            GetRobotState(),
            {"mid": "42", "expandMid": "43", "isExpanding": 1, "mapState": "built"},
            RobotMapStateEvent(
                {"mid": "42", "expandMid": "43", "isExpanding": 1, "mapState": "built"}
            ),
        ),
        (
            GetMopPos(),
            {"mid": "42", "value": "-100,200;300,-400"},
            MopPositionEvent("42", "-100,200;300,-400"),
        ),
        (GetMopPos(), {"mid": "42", "value": ""}, MopPositionEvent("42", "")),
    ],
)
async def test_native_map_state(
    command: Command, data: dict[str, Any], event: Event
) -> None:
    response, firmware = get_request_json(get_success_body(data))
    await assert_command(command, response, (firmware, event), device_class="298z64")
