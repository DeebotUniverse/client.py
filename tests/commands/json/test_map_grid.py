"""Native provisional map grid."""

from __future__ import annotations

from typing import Any

import pytest

from deebot_client.commands.json.map import GetMapInfo, MapInfoPing
from deebot_client.events.map import MapGridEvent
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_execute_command


@pytest.mark.parametrize(
    "fragment",
    [
        {
            "height": 800,
            "length": 640000,
            "mid": "42",
            "pixel": 50,
            "startX": 0,
            "startY": 0,
            "totalHeight": 800,
            "totalWidth": 800,
            "type": "ol",
            "width": 800,
            "value": "synthetic-grid",
        },
        {"mid": "42", "type": "ol", "value": "fragment", "index": 1, "totalCount": 2},
    ],
)
async def test_native_map_grid(fragment: dict[str, Any]) -> None:
    command = GetMapInfo("42")
    assert command._args == {"mid": "42", "type": "ol"}
    response, firmware = get_request_json(get_success_body(fragment))
    await assert_command(
        command, response, (firmware, MapGridEvent(fragment)), device_class="298z64"
    )


async def test_native_map_grid_ping() -> None:
    await assert_execute_command(MapInfoPing(), {})
