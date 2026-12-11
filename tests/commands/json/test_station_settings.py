"""Tests for composite station and mop settings."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from deebot_client.commands.json.charge_time import GetChargeTime, SetChargeTime
from deebot_client.commands.json.mop_expand import GetMopExpand, SetMopExpand
from deebot_client.commands.json.super_charge import GetSuperCharge, SetSuperCharge
from deebot_client.events import ChargeTimeEvent, MopExpandEvent, SuperChargeEvent
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_set_command

if TYPE_CHECKING:
    from deebot_client.commands.json.common import JsonGetCommand, JsonSetCommand
    from deebot_client.events import Event


@pytest.mark.parametrize(
    ("command", "payload", "event"),
    [
        (GetSuperCharge(), {"enable": 1, "level": 0}, SuperChargeEvent(True, 0)),
        (GetMopExpand(), {"enable": 1, "level": 1}, MopExpandEvent(True, 1)),
        (
            GetChargeTime(),
            {"enable": 1, "start": "22:30", "end": "06:00"},
            ChargeTimeEvent(True, "22:30", "06:00"),
        ),
    ],
)
async def test_read_setting(
    command: JsonGetCommand,
    payload: dict[str, Any],
    event: Event,
) -> None:
    response, firmware = get_request_json(get_success_body(payload))
    await assert_command(command, response, (firmware, event), device_class="298z64")


@pytest.mark.parametrize(
    ("command", "payload", "event"),
    [
        (SetSuperCharge(True, 1), {"enable": 1, "level": 1}, SuperChargeEvent(True, 1)),
        (SetMopExpand(True, 0), {"enable": 1, "level": 0}, MopExpandEvent(True, 0)),
        (
            SetChargeTime(True, "22:30", "06:00"),
            {"enable": 1, "start": "22:30", "end": "06:00"},
            ChargeTimeEvent(True, "22:30", "06:00"),
        ),
    ],
)
async def test_write_setting(
    command: JsonSetCommand,
    payload: dict[str, Any],
    event: Event,
) -> None:
    await assert_set_command(command, payload, event)
