"""Native quick construction and KPL reconstruction."""

from __future__ import annotations

import pytest

from deebot_client.commands.json.map.building import QuickBuilding, ReBuilding
from deebot_client.hardware import get_static_device_info
from tests.commands.json import assert_execute_command


@pytest.mark.parametrize("device_class", ["twunby", "kr0277", "298z64"])
async def test_building_capabilities(device_class: str) -> None:
    info = await get_static_device_info(device_class)
    assert info is not None
    caps = info.capabilities.map
    assert caps is not None
    if device_class != "298z64":
        assert caps.quick_building is None
        assert caps.rebuild is None
        return
    assert caps.quick_building is not None
    assert caps.rebuild is not None
    quick_build = caps.quick_building.execute()
    assert isinstance(quick_build, QuickBuilding)
    await assert_execute_command(
        quick_build,
        {"act": "start", "content": {"type": "quickBuilding"}, "router": "plan"},
    )
    rebuild = caps.rebuild.execute("1874474245")
    assert isinstance(rebuild, ReBuilding)
    await assert_execute_command(
        rebuild,
        {
            "act": "start",
            "content": {"type": "reBuilding", "value": "1874474245"},
            "router": "plan",
        },
    )
