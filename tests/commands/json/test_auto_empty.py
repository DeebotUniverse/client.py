"""Auto empty tests."""

from __future__ import annotations

from typing import Any
from unittest.mock import Mock

import pytest

from deebot_client.commands import StationAction
from deebot_client.commands.json.auto_empty import (
    AutoEmptyStationAction,
    GetAutoEmpty,
    SetAutoEmpty,
)
from deebot_client.event_bus import EventBus
from deebot_client.events.auto_empty import AutoEmptyEvent, Frequency
from deebot_client.message import HandlingState
from tests.helpers import (
    get_request_json,
    get_success_body,
)

from . import assert_command, assert_execute_command


@pytest.mark.parametrize(
    ("json", "expected"),
    [
        (
            {"enable": 1, "frequency": "10"},
            AutoEmptyEvent(True, Frequency.MIN_10),
        ),
        (
            {"enable": 1, "frequency": "15"},
            AutoEmptyEvent(True, Frequency.MIN_15),
        ),
        (
            {"enable": 1, "frequency": "25"},
            AutoEmptyEvent(True, Frequency.MIN_25),
        ),
        (
            {"enable": 0, "frequency": "auto"},
            AutoEmptyEvent(False, Frequency.AUTO),
        ),
        (
            {"enable": 1, "frequency": "auto"},
            AutoEmptyEvent(True, Frequency.AUTO),
        ),
        (
            {"enable": 1, "frequency": "smart"},
            AutoEmptyEvent(True, Frequency.SMART),
        ),
        (
            # DEEBOT N8 PRO (snxbvc) includes the station status
            {"status": 0, "enable": 1, "frequency": "auto"},
            AutoEmptyEvent(True, Frequency.AUTO),
        ),
        (
            # DEEBOT T9+ (um2ywg) has no frequency
            {"status": 0, "enable": 1},
            AutoEmptyEvent(True, None),
        ),
    ],
)
async def test_GetAutoEmpty(json: dict[str, Any], expected: AutoEmptyEvent) -> None:
    """Test GetAutoEmpty."""
    json, firmware_event = get_request_json(get_success_body(json))
    await assert_command(GetAutoEmpty(), json, (firmware_event, expected))


@pytest.mark.parametrize(
    ("enabled", "frequency", "args"),
    [
        (
            True,
            "min_10",
            {"enable": 1, "frequency": "10"},
        ),
        (
            True,
            Frequency.MIN_10,
            {"enable": 1, "frequency": "10"},
        ),
        (
            True,
            "smart",
            {"enable": 1, "frequency": "smart"},
        ),
        (
            False,
            "min_10",
            {"enable": 0, "frequency": "10"},
        ),
        (
            False,
            Frequency.MIN_10,
            {"enable": 0, "frequency": "10"},
        ),
        (
            False,
            "smart",
            {"enable": 0, "frequency": "smart"},
        ),
        (
            None,
            "min_10",
            {"frequency": "10"},
        ),
        (
            None,
            Frequency.MIN_10,
            {"frequency": "10"},
        ),
        (
            None,
            "smart",
            {"frequency": "smart"},
        ),
        (
            True,
            None,
            {"enable": 1},
        ),
        (
            False,
            None,
            {"enable": 0},
        ),
    ],
)
async def test_SetAutoEmpty(
    enabled: bool,
    frequency: str | Frequency | None,
    args: dict[str, Any],
) -> None:
    """Test SetAutoEmpty."""
    command = SetAutoEmpty(enabled, frequency)
    await assert_execute_command(command, args)


@pytest.mark.parametrize(
    ("body", "refresh"),
    [
        ({"code": 0, "msg": "ok"}, True),
        ({"code": 500, "msg": "fail"}, False),
    ],
)
def test_SetAutoEmpty_requests_refresh(body: dict[str, Any], refresh: bool) -> None:
    """Test SetAutoEmpty requests a refresh, as some models send no onAutoEmpty."""
    event_bus = Mock(spec_set=EventBus)
    result = SetAutoEmpty._handle_body(event_bus, body)

    assert (result.state == HandlingState.SUCCESS) is refresh
    if refresh:
        event_bus.request_refresh.assert_called_once_with(AutoEmptyEvent)
    else:
        event_bus.request_refresh.assert_not_called()


async def test_AutoEmptyStationAction() -> None:
    """Test AutoEmptyStationAction."""
    command = AutoEmptyStationAction(StationAction.EMPTY_DUSTBIN)
    await assert_execute_command(command, {"act": "start"})


@pytest.mark.parametrize(
    "action",
    [StationAction.DRY_MOP, StationAction.CLEAN_BASE, StationAction.WASH_MOP],
)
def test_AutoEmptyStationAction_unsupported(action: StationAction) -> None:
    """Test AutoEmptyStationAction with unsupported actions."""
    with pytest.raises(ValueError, match="is not supported"):
        AutoEmptyStationAction(action)
