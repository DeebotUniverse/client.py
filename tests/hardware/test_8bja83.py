from __future__ import annotations

from deebot_client import hardware
from deebot_client.commands import StationAction
from deebot_client.commands.json.custom import CustomCommand


async def test_8bja83_station_actions() -> None:
    info = await hardware.get_static_device_info("8bja83")
    assert info is not None

    capabilities = info.capabilities
    assert capabilities.station is not None
    action = capabilities.station.action

    assert action.types == (
        StationAction.EMPTY_DUSTBIN,
        StationAction.DRY_MOP,
        StationAction.WASH_MOP,
    )

    empty = action.execute(StationAction.EMPTY_DUSTBIN)
    assert empty.NAME == "stationAction"
    assert empty._args == {"act": 1, "type": 1}

    dry = action.execute(StationAction.DRY_MOP)
    assert dry.NAME == "stationAction"
    assert dry._args == {"act": 1, "type": 2}

    wash = action.execute(StationAction.WASH_MOP)
    assert isinstance(wash, CustomCommand)
    assert wash.NAME == "clean_V2"
    assert wash._args["content"]["type"] == "washing"
