"""Tests for automatic detergent dispensing commands."""

from __future__ import annotations

import pytest

from deebot_client.commands.json.auto_add_cleaner import (
    GetAutoAddCleaner,
    SetAutoAddCleaner,
)
from deebot_client.events import AutoAddCleanerEvent
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_set_enable_command


@pytest.mark.parametrize("enabled", [False, True])
async def test_get_auto_add_cleaner(enabled: bool) -> None:
    response, firmware_event = get_request_json(
        get_success_body({"enable": int(enabled), "state": 0, "error": [0]})
    )
    await assert_command(
        GetAutoAddCleaner(),
        response,
        (firmware_event, AutoAddCleanerEvent(enabled, 0, (0,))),
        device_class="298z64",
    )


@pytest.mark.parametrize("enabled", [False, True])
async def test_set_auto_add_cleaner(enabled: bool) -> None:
    await assert_set_enable_command(
        SetAutoAddCleaner(enabled), AutoAddCleanerEvent, enabled=enabled
    )
