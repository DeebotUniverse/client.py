from __future__ import annotations

from deebot_client.commands.json.charge_state import GetChargeState
from deebot_client.commands.json.clean import CleanV2, GetCleanInfoV2
from deebot_client.commands.json.map import GetMapInfoV2, GetMapSetV2
from deebot_client.commands.json.work_state import GetWorkState
from deebot_client.hardware.x9ugz3 import get_device_info


def test_x9ugz3_uses_v2_commands() -> None:
    capabilities = get_device_info().capabilities

    assert capabilities.clean.action.command is CleanV2
    assert capabilities.state.get == [
        GetChargeState(),
        GetCleanInfoV2(),
        GetWorkState(),
    ]

    assert capabilities.map is not None
    assert capabilities.map.info is not None
    assert capabilities.map.info.execute is GetMapInfoV2
    assert capabilities.map.set.execute is GetMapSetV2
