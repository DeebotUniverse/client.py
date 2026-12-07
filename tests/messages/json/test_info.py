"""Native bundled notification routing."""

from __future__ import annotations

from unittest.mock import AsyncMock

import orjson
import pytest

from deebot_client.event_bus import EventBus
from deebot_client.events import ErrorCodesEvent, ReminderEvent
from deebot_client.events.network import FirmwareDetailsEvent, WifiListEvent
from deebot_client.hardware import get_static_device_info
from deebot_client.message import HandlingState
from deebot_client.messages import get_message


@pytest.mark.parametrize("first", [0, 1])
async def test_info_fragments(first: int) -> None:
    info = await get_static_device_info("298z64")
    assert info is not None
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onInfo", info)
    assert decoder is not None
    bundle = {
        "getFWInfo": {"code": 0, "data": {"fw_ver": "1.75.1"}},
        "getWifiList": {
            "code": 0,
            "data": {
                "state": "ok",
                "list": [{"ssid": "test", "password": "synthetic"}],
            },
        },
        "getError": {"code": 0, "data": {"code": [103, 105]}},
        "getReminder": {"code": 500, "data": {"code": [4]}},
    }
    value = orjson.dumps({"body": {"data": bundle}}).decode()
    for index, chunk in (
        (first + 1, value[20:]),
        (first + 1, value[20:]),
        (first, value[:20]),
    ):
        result = decoder.handle(
            bus, {"body": {"data": {"d_val": chunk, "d_seq": str(index), "d_sum": "2"}}}
        )
        assert result.state == HandlingState.SUCCESS
        if index != first:
            assert bus.get_last_event(FirmwareDetailsEvent) is None
    assert bus.get_last_event(FirmwareDetailsEvent) == FirmwareDetailsEvent(
        "1.75.1", None, None
    )
    assert bus.get_last_event(WifiListEvent) == WifiListEvent("ok", [{"ssid": "test"}])
    assert bus.get_last_event(ErrorCodesEvent) == ErrorCodesEvent((103, 105))
    assert bus.get_last_event(ReminderEvent) is None
    await bus.teardown()


async def test_info_single_fragment() -> None:
    info = await get_static_device_info("298z64")
    assert info is not None
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onInfo", info)
    assert decoder is not None
    bundle = orjson.dumps({"getReminder": {"code": 0, "data": {"code": [4]}}}).decode()
    value = orjson.dumps({"body": {"data": bundle}}).decode()
    assert (
        decoder.handle(
            bus, {"body": {"data": {"d_seq": 1, "d_sum": 1, "d_val": value}}}
        ).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(ReminderEvent) == ReminderEvent((4,))
    await bus.teardown()


async def test_fw_info_notification() -> None:
    info = await get_static_device_info("298z64")
    assert info is not None
    bus = EventBus(AsyncMock(), info.capabilities)
    decoder = get_message("onFWInfo", info)
    assert decoder is not None
    assert (
        decoder.handle(
            bus, {"body": {"data": {"ver": "1.75.1", "ai_ver": "1.0"}}}
        ).state
        == HandlingState.SUCCESS
    )
    assert bus.get_last_event(FirmwareDetailsEvent) == FirmwareDetailsEvent(
        "1.75.1", "1.0", None
    )
    await bus.teardown()
