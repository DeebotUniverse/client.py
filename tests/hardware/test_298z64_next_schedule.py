"""Native upcoming schedule list and envelope."""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock

import pytest

from deebot_client.commands.json.schedule import GetNextSchedule
from deebot_client.event_bus import EventBus
from deebot_client.events import NextScheduleEvent
from deebot_client.hardware import get_static_device_info
from deebot_client.message import HandlingState
from deebot_client.messages.json.schedule import OnNextSchedule
from tests.commands.json import assert_command
from tests.helpers import get_request_json, get_success_body


@pytest.mark.parametrize("wrapped", [False, True])
@pytest.mark.parametrize(
    "schedules",
    [[], [{"sid": "17", "enable": 1, "sendType": 1, "sendTs": 1796500000000}]],
)
async def test_next_schedule_forms(
    wrapped: bool, schedules: list[dict[str, Any]]
) -> None:
    data = {"data": schedules} if wrapped else schedules
    info = await get_static_device_info("298z64")
    assert info is not None
    bus = EventBus(AsyncMock(), info.capabilities)
    bus.notify(NextScheduleEvent([{"sid": "old"}]))
    expected = NextScheduleEvent(schedules)
    assert (
        OnNextSchedule.handle(bus, {"body": {"data": data}}).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(NextScheduleEvent) == expected
    await bus.teardown()
    response, firmware = get_request_json(get_success_body(data))
    response["resp"]["body"]["data"] = data
    await assert_command(
        GetNextSchedule(), response, (firmware, expected), device_class="298z64"
    )


@pytest.mark.parametrize(
    "data", [{}, {"data": None}, {"data": "invalid"}, {"data": {}}]
)
async def test_malformed_next_schedule_preserves_state(data: dict[str, Any]) -> None:
    info = await get_static_device_info("298z64")
    assert info is not None
    bus = EventBus(AsyncMock(), info.capabilities)
    previous = NextScheduleEvent([{"sid": "old"}])
    bus.notify(previous)
    assert (
        OnNextSchedule.handle(bus, {"body": {"data": data}}).state
        == HandlingState.ANALYSE_LOGGED
    )
    assert bus.get_last_event(NextScheduleEvent) == previous
    await bus.teardown()
