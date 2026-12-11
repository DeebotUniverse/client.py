"""Decode native Wi-Fi coverage without treating it as occupancy."""

from __future__ import annotations

from base64 import b64encode
from compression import zstd
from typing import Any
from unittest.mock import AsyncMock

import orjson
import pytest

from deebot_client.commands.json.map import GetWifiSignalGrid
from deebot_client.event_bus import EventBus
from deebot_client.events.map import MapGridEvent, WifiSignalGridEvent
from deebot_client.hardware import get_static_device_info
from deebot_client.map import WifiSignalGrid, decode_wifi_signal_grid
from deebot_client.message import HandlingState
from deebot_client.messages.json.map import OnMapInfo
from tests.commands.json import assert_command
from tests.helpers import get_request_json, get_success_body


def _entry(map_id: str, kind: str = "st", **changes: Any) -> dict[str, Any]:
    grid = {
        "width": 2,
        "height": 3,
        "length": 6,
        "pixel": 50,
        "startX": 10,
        "startY": 20,
        "totalWidth": 800,
        "totalHeight": 800,
        "value": b64encode(zstd.compress(bytes([9, 10, 60, 61, 42, 0]))).decode(),
        **changes,
    }
    return {
        "map_id": map_id,
        "rn": "onMapInfo",
        "type": kind,
        "data": orjson.dumps({"body": {"data": grid}}).decode(),
    }


def _response(*entries: dict[str, Any]) -> dict[str, Any]:
    return {"code": 0, "data": {"data": list(entries)}}


def test_selected_wifi_grid() -> None:
    result = decode_wifi_signal_grid(
        _response(
            _entry("43"),
            _entry("42", "ol"),
            _entry("42"),
        ),
        "42",
    )
    assert result == WifiSignalGrid(
        "42", 2, 3, 50, 10, 20, 800, 800, bytes([9, 10, 60, 61, 42, 0])
    )
    assert result is not None
    assert result.signal_at(0, 0) is None
    assert result.signal_at(0, 1) == 10
    assert result.signal_at(0, 2) == 60
    assert result.signal_at(1, 0) is None
    assert result.signal_at(1, 1) == 42
    assert result.signal_at(1, 2) is None
    assert result.signal_at(2, 0) is None


def test_grid_defaults_and_v2() -> None:
    entry = _entry("42", pixelWidth=25, startX=0, startY=0, totalWidth=2, totalHeight=3)
    entry["rn"] = "onMapInfo_V2"
    result = decode_wifi_signal_grid(_response(entry), "42")
    assert result is not None
    assert (result.pixel, result.total_width, result.total_height) == (25, 2, 3)


@pytest.mark.parametrize(
    "changes",
    [
        {"width": 3},
        {"length": 7},
        {"startX": -1},
        {"pixel": -50},
        {"value": "invalid"},
        {"totalWidth": 1},
        {"height": "3"},
    ],
)
def test_invalid_signal_grid(changes: dict[str, Any]) -> None:
    assert decode_wifi_signal_grid(_response(_entry("42", **changes)), "42") is None


def test_missing_or_failed_response() -> None:
    assert decode_wifi_signal_grid(_response(_entry("43")), "42") is None
    assert decode_wifi_signal_grid(_response(_entry("42", "ol")), "42") is None
    assert decode_wifi_signal_grid({"code": 1}, "42") is None


@pytest.mark.parametrize("device_class", ["twunby", "298z64"])
async def test_native_wifi_grid(device_class: str) -> None:
    info = await get_static_device_info(device_class)
    assert info is not None
    caps = info.capabilities.map
    assert caps is not None
    entry = _entry("42")
    data = orjson.loads(entry["data"])["body"]["data"]
    data.update(mid="42", type="st")
    expected = decode_wifi_signal_grid(_response(entry), "42")
    assert expected is not None
    bus = EventBus(AsyncMock(), info.capabilities)
    result = OnMapInfo.handle(bus, {"body": {"data": data}})
    if device_class == "298z64":
        assert caps.wifi_signal_grid is not None
        assert caps.wifi_signal_grid.execute("42") == GetWifiSignalGrid("42")
        assert result.state == HandlingState.SUCCESS
        assert bus.get_last_event(WifiSignalGridEvent) == WifiSignalGridEvent(expected)
        response, firmware = get_request_json(get_success_body(data))
        await assert_command(
            GetWifiSignalGrid("42"),
            response,
            (firmware, WifiSignalGridEvent(expected)),
            device_class=device_class,
        )
        assert info.capabilities.get_refresh_commands(WifiSignalGridEvent) == []
    else:
        assert caps.wifi_signal_grid is None
        assert result.state == HandlingState.ANALYSE_LOGGED
        assert bus.get_last_event(WifiSignalGridEvent) is None
    assert bus.get_last_event(MapGridEvent) is None
    await bus.teardown()


@pytest.mark.parametrize("changes", [{"mid": ""}, {"length": 5}, {"value": "invalid"}])
async def test_invalid_native_wifi_grid(changes: dict[str, Any]) -> None:
    info = await get_static_device_info("298z64")
    assert info is not None
    bus = EventBus(AsyncMock(), info.capabilities)
    data = orjson.loads(_entry("42")["data"])["body"]["data"]
    data.update(mid="42", type="st")
    data.update(changes)
    assert (
        OnMapInfo.handle(bus, {"body": {"data": data}}).state
        == HandlingState.ANALYSE_LOGGED
    )
    assert bus.get_last_event(WifiSignalGridEvent) is None
    assert bus.get_last_event(MapGridEvent) is None
    await bus.teardown()
