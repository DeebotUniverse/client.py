"""Provisional grid assembly using the native renderer."""

from __future__ import annotations

from base64 import b64encode
from compression import zstd
from typing import Any
from unittest.mock import AsyncMock

import pytest

from deebot_client.event_bus import EventBus
from deebot_client.events.map import MapGridEvent
from deebot_client.hardware import get_static_device_info
from deebot_client.map import Map, ProvisionalMapGrid

from .common import block_till_done


def _grid(
    map_id: str = "42", pixels: bytes = bytes([1, 2, 0, 0, 0, 3])
) -> dict[str, Any]:
    return {
        "mid": map_id,
        "type": "ol",
        "width": 2,
        "height": 3,
        "startX": 400,
        "startY": 400,
        "totalWidth": 800,
        "totalHeight": 800,
        "pixel": 50,
        "length": 6,
        "value": b64encode(zstd.compress(pixels)).decode(),
    }


def test_full_grid() -> None:
    grid = ProvisionalMapGrid()
    grid.update(_grid())
    svg = grid.get_svg("42")
    assert svg is not None
    assert 'viewBox="0 -3 2 3"' in svg
    assert "data:image/png;base64," in svg
    assert grid.get_svg("43") is None


@pytest.mark.parametrize("first", [0, 1])
def test_fragments(first: int) -> None:
    data = _grid()
    value = data["value"]
    left = {**data, "index": str(first), "totalCount": "2", "value": value[:10]}
    right = {**data, "index": str(first + 1), "totalCount": "2", "value": value[10:]}
    grid = ProvisionalMapGrid()
    grid.update(right)
    grid.update(right)
    assert grid.get_svg("42") is None
    grid.update(left)
    expected = ProvisionalMapGrid()
    expected.update(data)
    assert grid.get_svg("42") == expected.get_svg("42")
    assert grid.get_svg("42") is not None


def test_separate_maps() -> None:
    data = _grid()
    value = data["value"]
    grid = ProvisionalMapGrid()
    grid.update({**data, "index": 0, "totalCount": 2, "value": value[:10]})
    grid.update({**data, "mid": "43", "index": 1, "totalCount": 2, "value": value[10:]})
    assert grid.get_svg("43") is None
    grid.update({**data, "mid": "43", "index": 0, "totalCount": 2, "value": value[:10]})
    assert grid.get_svg("43") is not None
    assert grid.get_svg("42") is None


@pytest.mark.parametrize(
    "changes",
    [
        {"type": "st"},
        {"width": 3},
        {"pixel": 100},
        {"value": "invalid"},
        {"totalCount": 2, "index": 5},
        {"length": 8},
    ],
)
def test_invalid_grid_preserves_last_good_grid(changes: dict[str, Any]) -> None:
    grid = ProvisionalMapGrid()
    grid.update(_grid())
    previous = grid.get_svg("42")
    assert previous is not None
    grid.update({**_grid("43"), **changes})
    assert grid.get_svg("42") == previous
    assert grid.get_svg("43") is None


def test_empty_grid_clears_previous_image() -> None:
    grid = ProvisionalMapGrid()
    grid.update(_grid())
    assert grid.get_svg("42") is not None
    grid.update(_grid(pixels=bytes(6)))
    assert grid.get_svg("42") is None


async def test_provisional_map_event_integration() -> None:
    info = await get_static_device_info("298z64")
    assert info is not None
    caps = info.capabilities
    assert caps.map is not None
    execute = AsyncMock()
    bus = EventBus(execute, caps)
    device_map = Map(execute, bus, caps.map)
    bus.notify(MapGridEvent(_grid()))
    await block_till_done(bus)
    assert device_map.get_provisional_svg_map("42") is not None
    assert device_map.get_provisional_svg_map("43") is None
    await device_map.teardown()
    assert device_map.get_provisional_svg_map("42") is None
    await bus.teardown()
