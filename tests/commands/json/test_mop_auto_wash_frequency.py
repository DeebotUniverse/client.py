from __future__ import annotations

from typing import Any
from unittest.mock import Mock, call

import meteorjson
import pytest

from deebot_client.commands.json import GetMopAutoWashFrequency, SetMopAutoWashFrequency
from deebot_client.event_bus import EventBus
from deebot_client.events.mop_auto_wash_frequency import MopAutoWashFrequencyEvent
from tests.helpers import (
    get_message_json,
    get_request_json,
    get_success_body,
)

from . import assert_command, assert_set_command


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        ({"interval": 10}, MopAutoWashFrequencyEvent(10)),
        (
            {"interval": 15},
            MopAutoWashFrequencyEvent(15),
        ),
        (
            {"interval": 25},
            MopAutoWashFrequencyEvent(25),
        ),
    ],
)
async def test_GetMopAutoWashFrequency(
    data: dict[str, Any], expected: MopAutoWashFrequencyEvent
) -> None:
    json, firmware_event = get_request_json(get_success_body(data))
    await assert_command(GetMopAutoWashFrequency(), json, (firmware_event, expected))


@pytest.mark.parametrize(("value"), [10, 15, 25])
async def test_SetMopAutoWashFrequency(value: int) -> None:
    command = SetMopAutoWashFrequency(value)
    args = {"interval": value}
    await assert_set_command(command, args, MopAutoWashFrequencyEvent(value))


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        ({"mode": 3}, []),
        ({"dryMop": 1}, []),
        ({"wiseMode": 2, "interval": 15}, [MopAutoWashFrequencyEvent(15)]),
    ],
)
def test_SetMopAutoWashFrequency_mqtt_p2p_from_app(
    data: dict[str, Any], expected: list[MopAutoWashFrequencyEvent]
) -> None:
    """Test that the app can change other wash settings without the interval."""
    event_bus = Mock(spec_set=EventBus)

    command = SetMopAutoWashFrequency.create_from_mqtt(
        meteorjson.dumps({"body": {"data": data}})
    )
    response, firmware_event = get_message_json(get_success_body())
    command.handle_mqtt_p2p(event_bus, meteorjson.dumps(response))

    assert event_bus.notify.call_args_list == [
        call(event) for event in (firmware_event, *expected)
    ]
