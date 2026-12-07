from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from deebot_client.commands.json import GetError
from deebot_client.events import ErrorCodesEvent, ErrorEvent, StateEvent
from deebot_client.models import State
from tests.helpers import get_request_json, get_success_body

from . import assert_command

if TYPE_CHECKING:
    from collections.abc import Sequence

    from deebot_client.events.base import Event


@pytest.mark.parametrize(
    ("body", "expected_events"),
    [
        ({"code": [0]}, (ErrorEvent(0, "NoError: Robot is operational"),)),
        ({"code": []}, (ErrorEvent(0, "NoError: Robot is operational"),)),
        (
            {"code": [105]},
            (StateEvent(State.ERROR), ErrorEvent(105, "Stuck: Robot is stuck")),
        ),
    ],
)
async def test_getErrors(
    body: dict[str, Any], expected_events: Sequence[Event]
) -> None:
    json, firmware_event = get_request_json(get_success_body(body))
    await assert_command(GetError(), json, (firmware_event, *expected_events))


@pytest.mark.parametrize(
    ("codes", "events"),
    [
        ([], (ErrorCodesEvent(()), ErrorEvent(0, "NoError: Robot is operational"))),
        ([0], (ErrorCodesEvent((0,)), ErrorEvent(0, "NoError: Robot is operational"))),
        (
            [103, 99999, 105],
            (
                ErrorCodesEvent((103, 99999, 105)),
                StateEvent(State.ERROR),
                ErrorEvent(105, "Stuck: Robot is stuck"),
            ),
        ),
    ],
)
async def test_native_error_inventory(
    codes: list[int], events: Sequence[Event]
) -> None:
    response, firmware = get_request_json(get_success_body({"code": codes}))
    await assert_command(
        GetError(), response, (firmware, *events), device_class="298z64"
    )
