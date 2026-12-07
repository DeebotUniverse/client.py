"""Check the profile's selectable values and distinct native setting setters."""

from __future__ import annotations

from dataclasses import fields

import pytest

from deebot_client.capabilities import CapabilitySetTypes
from deebot_client.commands.json.mop_auto_wash_frequency import (
    GetMopAutoWashFrequency,
    SetWashInfo,
    WashSetting,
)
from deebot_client.commands.json.switch_state import (
    GetSwitchState,
    SetSwitchState,
    SwitchFunction,
)
from deebot_client.events.mop_auto_wash_frequency import (
    MopAutoWashFrequencyEvent,
    WashInfoEvent,
)
from deebot_client.events.switch_state import SwitchStateEvent
from deebot_client.hardware import get_static_device_info


@pytest.mark.parametrize("device_class", ["twunby", "298z64"])
async def test_named_settings_capabilities(device_class: str) -> None:
    info = await get_static_device_info(device_class)
    assert info is not None
    caps = info.capabilities
    assert caps.settings is not None
    switches = caps.settings.switch_state
    if device_class != "298z64":
        assert switches is None
        return
    assert switches is not None
    assert switches.state.get == [GetSwitchState(tuple(SwitchFunction))]
    mapped = set()
    for field in fields(switches):
        if field.name == "state":
            continue
        capability = getattr(switches, field.name)
        assert isinstance(capability, CapabilitySetTypes)
        function = SwitchFunction[field.name.upper()]
        mapped.add(function)
        assert capability.types == (
            (0, 1, 2, 3) if function == SwitchFunction.CARPET_STRATEGY else (0, 1)
        )
        assert capability.event is SwitchStateEvent
        assert capability.get is switches.state.get
        for value in capability.types:
            assert capability.set(value) == SetSwitchState(function, value)
    assert mapped == set(SwitchFunction) - {
        SwitchFunction.CONTINUOUS_CLEANING,
        SwitchFunction.CARPET_AUTO_FAN_BOOST,
        SwitchFunction.PET_SNAP,
    }
    assert caps.get_refresh_commands(SwitchStateEvent) == switches.state.get
    assert caps.clean.continuous is not None
    assert caps.settings.carpet_auto_fan_boost is not None


@pytest.mark.parametrize("device_class", ["twunby", "298z64"])
async def test_wash_settings_capabilities(device_class: str) -> None:
    info = await get_static_device_info(device_class)
    assert info is not None
    caps = info.capabilities
    station = caps.station
    assert station is not None
    assert caps.settings is not None
    wash = station.wash_info
    if device_class != "298z64":
        assert wash is None
        return
    assert wash is not None
    for setting, capability, choices in (
        (WashSetting.MODE, wash.mode, (0, 1, 2, 3)),
        (WashSetting.FREQUENCY_MODE, wash.frequency_mode, (0, 1, 2)),
        (WashSetting.DRY_MOP, wash.dry_mop, (0, 1)),
    ):
        assert capability is not None
        assert capability.types == choices
        assert capability.get is wash.state.get
        assert capability.event is WashInfoEvent
        for value in choices:
            assert capability.set(value) == SetWashInfo(setting, value)
    assert caps.get_refresh_commands(WashInfoEvent) == [GetMopAutoWashFrequency()]
    assert caps.get_refresh_commands(MopAutoWashFrequencyEvent) == [
        GetMopAutoWashFrequency()
    ]
    interval = caps.settings.mop_auto_wash_frequency
    assert isinstance(interval, CapabilitySetTypes)
    assert interval.types == (10, 15, 25)
    for value in interval.types:
        assert interval.set(value)._args == {"wiseMode": 0, "interval": value}
