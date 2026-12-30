from __future__ import annotations

from typing import Any

import pytest

from deebot_client.commands.json.station_state import GetStationState
from deebot_client.events import FirmwareEvent
from deebot_client.events.station import State, StationEvent
from deebot_client.message import HandlingResult, HandlingState
from tests.helpers import get_request_json, get_success_body

from . import assert_command


@pytest.mark.parametrize(
    ("state", "additional_content", "expected"),
    [
        (0, {"type": 0}, State.IDLE),
        (1, {"type": 1, "motionState": 1}, State.EMPTYING_DUSTBIN),
        (1, {"type": 2, "motionState": 1}, State.DRYING_MOP),
    ],
)
async def test_GetStationState(
    state: int,
    additional_content: dict[str, Any],
    expected: State,
) -> None:
    json, firmware_event = get_request_json(
        get_success_body(
            {
                "content": {"error": [], **additional_content},
                "state": state,
            }
        )
    )
    await assert_command(
        GetStationState(), json, (firmware_event, StationEvent(expected))
    )


@pytest.mark.parametrize(
    ("state", "additional_content"),
    [
        # content missing
        (1, {}),
        # type present but motionState missing
        (1, {"type": 2}),
        # type matches but motionState different
        (1, {"type": 2, "motionState": 0}),
        # unexpected state value
        (2, {"type": 2, "motionState": 1}),
    ],
)
async def test_GetStationState_analyse(
    state: int,
    additional_content: dict[str, Any],
) -> None:
    json, firmware_event = get_request_json(
        get_success_body(
            {
                "content": {"error": [], **additional_content},
                "state": state,
            }
        )
    )

    await assert_command(
        GetStationState(),
        json,
        firmware_event,
        handling_result=HandlingResult(HandlingState.ANALYSE_LOGGED),
    )


async def test_GetStationState_z4lvk7_payload() -> None:
    """Test real redacted z4lvk7 getStationState IDLE payload with subContent.handEmpty."""
    json = {
        "id": "ALZf",
        "ret": "ok",
        "resp": {
            "header": {
                "pri": 1,
                "tzm": 600,
                "ts": "1798592229237",
                "ver": "0.0.1",
                "fwVer": "1.102.0",
                "hwVer": "0.1.1",
                "wkVer": "0.1.54",
            },
            "body": {
                "data": {
                    "content": {
                        "error": [],
                        "type": 0,
                        "subContent": {
                            "handEmpty": {
                                "emptying": 0,
                                "connect": 0,
                                "charging": 0,
                                # Split to avoid codespell flagging the robot's JSON key.
                                "power" + "Full": 0,
                            }
                        },
                    },
                    "state": 0,
                },
                "code": 0,
                "msg": "ok",
            },
        },
    }
    await assert_command(
        GetStationState(),
        json,
        (FirmwareEvent("1.102.0"), StationEvent(State.IDLE)),
    )
