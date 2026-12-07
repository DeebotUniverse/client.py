"""Native three-level cleaning efficiency."""

from __future__ import annotations

import pytest

from deebot_client.commands.json.efficiency import GetCustomAreaMode, SetCustomAreaMode
from deebot_client.events.efficiency_mode import CustomAreaMode, CustomAreaModeEvent
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_set_command


@pytest.mark.parametrize("mode", list(CustomAreaMode))
async def test_custom_area_mode(mode: CustomAreaMode) -> None:
    response, firmware = get_request_json(get_success_body({"sweepMode": mode.value}))
    await assert_command(
        GetCustomAreaMode(),
        response,
        (firmware, CustomAreaModeEvent(mode)),
        device_class="298z64",
    )
    await assert_set_command(
        SetCustomAreaMode(mode), {"sweepMode": mode.value}, CustomAreaModeEvent(mode)
    )
