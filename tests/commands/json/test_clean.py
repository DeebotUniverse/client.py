from __future__ import annotations

from typing import TYPE_CHECKING, Any
from unittest.mock import Mock

import pytest

from deebot_client.commands.json import GetCleanInfo
from deebot_client.commands.json.clean import (
    Clean,
    CleanArea,
    CleanAreaFreeV2,
    CleanAreaV2,
    CleanV2,
    CleanV2ActOnly,
    GetCleanInfoV2,
)
from deebot_client.event_bus import EventBus
from deebot_client.events import FirmwareEvent, StateEvent
from deebot_client.models import ApiDeviceInfo, CleanAction, CleanMode, State
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_execute_command

if TYPE_CHECKING:
    from deebot_client.authentication import Authenticator


@pytest.mark.parametrize(
    ("command", "data", "expected"),
    [
        (
            GetCleanInfo,
            get_request_json(get_success_body({"trigger": "none", "state": "idle"})),
            StateEvent(State.IDLE),
        ),
        (
            GetCleanInfoV2,
            get_request_json(get_success_body({"trigger": "none", "state": "idle"})),
            StateEvent(State.IDLE),
        ),
        (
            GetCleanInfoV2,
            get_request_json(
                get_success_body(
                    {
                        "trigger": "none",
                        "state": "washing",
                        "cleanState": {
                            "cid": "122",
                            "router": "plan",
                            "motionState": "pause",
                            "content": {"subContent": {"type": "auto"}},
                            "cmode": 2,
                        },
                    }
                )
            ),
            StateEvent(State.PAUSED),
        ),
    ],
)
async def test_GetCleanInfo(
    command: type[GetCleanInfo],
    data: tuple[dict[str, Any], FirmwareEvent],
    expected: StateEvent,
) -> None:
    json, firmware_event = data
    await assert_command(command(), json, (firmware_event, expected))


@pytest.mark.parametrize("command_type", [Clean, CleanV2, CleanV2ActOnly])
@pytest.mark.parametrize(
    ("action", "state", "expected"),
    [
        (CleanAction.START, None, CleanAction.START),
        (CleanAction.START, State.PAUSED, CleanAction.RESUME),
        (CleanAction.START, State.DOCKED, CleanAction.START),
        (CleanAction.RESUME, None, CleanAction.RESUME),
        (CleanAction.RESUME, State.PAUSED, CleanAction.RESUME),
        (CleanAction.RESUME, State.DOCKED, CleanAction.START),
        (CleanAction.STOP, None, CleanAction.STOP),
        (CleanAction.STOP, State.CLEANING, CleanAction.STOP),
        (CleanAction.STOP, State.PAUSED, CleanAction.STOP),
        (CleanAction.STOP, State.DOCKED, CleanAction.STOP),
    ],
)
async def test_Clean_act(
    authenticator: Authenticator,
    api_device_info: ApiDeviceInfo,
    command_type: type[Clean],
    action: CleanAction,
    state: State | None,
    expected: CleanAction,
) -> None:
    event_bus = Mock(spec_set=EventBus)
    event_bus.get_last_event.return_value = (
        StateEvent(state) if state is not None else None
    )
    command = command_type(action)

    await command.execute(authenticator, api_device_info, event_bus)

    assert isinstance(command._args, dict)
    assert command._args["act"] == expected.value

    if command_type is CleanV2:
        assert isinstance(command._args["content"], dict)


@pytest.mark.parametrize(
    ("command", "args"),
    [
        (
            CleanArea(CleanMode.SPOT_AREA, [5, 8]),
            {"act": "start", "type": "spotArea", "content": "5,8", "count": 1},
        ),
        (
            CleanAreaV2(CleanMode.SPOT_AREA, [5, 8]),
            {"act": "start", "content": {"type": "spotArea", "value": "5,8"}},
        ),
        (
            CleanArea(CleanMode.CUSTOM_AREA, [1580.0, -4087.0, 3833.0, -7525.0]),
            {
                "act": "start",
                "type": "customArea",
                "content": "1580.0,-4087.0,3833.0,-7525.0",
                "count": 1,
            },
        ),
        (
            CleanAreaV2(CleanMode.CUSTOM_AREA, [1580.0, -4087.0, 3833.0, -7525.0]),
            {
                "act": "start",
                "content": {
                    "type": "customArea",
                    "value": "1580.0,-4087.0,3833.0,-7525.0",
                },
            },
        ),
        (
            CleanAreaV2(CleanMode.FREE_CLEAN, [5, 8]),
            {
                "act": "start",
                "content": {"type": "freeClean", "value": "1,5,8"},
            },
        ),
        (
            CleanAreaV2(CleanMode.FREE_CLEAN, [0], cleanings=2),
            {
                "act": "start",
                "content": {"type": "freeClean", "value": "2,0"},
            },
        ),
    ],
    ids=[
        "Rooms",
        "Rooms V2",
        "Coordinates",
        "Coordinates V2",
        "FreeClean",
        "FreeClean single room 2x",
    ],
)
async def test_CleanArea(
    command: CleanArea | CleanAreaV2, args: dict[str, str]
) -> None:
    await assert_execute_command(command, args)


@pytest.mark.parametrize(
    ("mode", "area"),
    [
        (CleanMode.AUTO, [1]),
        (CleanMode.FREE_CLEAN, [1]),
        (CleanMode.CUSTOM_AREA, []),
        (CleanMode.CUSTOM_AREA, [1, 2, 3]),
        (CleanMode.CUSTOM_AREA, [1, 2, 1, 3]),
    ],
)
def test_invalid_selection(mode: CleanMode, area: list[int | float]) -> None:
    with pytest.raises(
        ValueError, match=r"not supported|four integer coordinates|Empty rectangle"
    ):
        CleanAreaFreeV2(mode, area)


@pytest.mark.parametrize("count", [0, 3, True, 1.0])
def test_invalid_free_clean_count(count: int) -> None:
    with pytest.raises(ValueError, match="Expected one or two passes"):
        CleanAreaFreeV2(CleanMode.SPOT_AREA, [9], count)
