"""Native one/two-pass settings and unchanged generic setter."""

from __future__ import annotations

import pytest

from deebot_client.capabilities import CapabilityNumber
from deebot_client.commands.json.clean_count import (
    GetCleanCount,
    SetCleanCount,
    SetCleanCountOnceOrTwice,
)
from deebot_client.events import CleanCountEvent
from deebot_client.hardware import get_static_device_info
from tests.commands.json import assert_set_command


@pytest.mark.parametrize("count", [1, 2])
async def test_native_count(count: int) -> None:
    info = await get_static_device_info("298z64")
    assert info is not None
    capability = info.capabilities.clean.count
    assert isinstance(capability, CapabilityNumber)
    assert (capability.min, capability.max) == (1, 2)
    assert capability.get == [GetCleanCount()]
    assert capability.event is CleanCountEvent
    assert capability.set is SetCleanCountOnceOrTwice
    await assert_set_command(
        capability.set(count), {"count": count}, CleanCountEvent(count)
    )


async def test_generic_count_unchanged() -> None:
    info = await get_static_device_info("twunby")
    assert info is not None
    capability = info.capabilities.clean.count
    assert capability is not None
    assert capability.set is SetCleanCount
    await assert_set_command(capability.set(3), {"count": 3}, CleanCountEvent(3))
