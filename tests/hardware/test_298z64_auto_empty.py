"""Verify the old and native auto-empty contracts side by side."""

from __future__ import annotations

from unittest.mock import Mock

import pytest

from deebot_client.authentication import Authenticator
from deebot_client.capabilities import CapabilitySetTypes
from deebot_client.command import CommandMqttP2P
from deebot_client.commands import COMMANDS_WITH_MQTT_P2P_HANDLING
from deebot_client.commands.json.auto_empty import (
    GetAutoEmpty,
    SetAutoEmpty,
    SetAutoEmptyIntensity,
    SetAutoEmptyWithIntensity,
)
from deebot_client.const import DataType
from deebot_client.event_bus import EventBus
from deebot_client.events.auto_empty import (
    AutoEmptyDetailsEvent,
    AutoEmptyEvent,
    Frequency,
)
from deebot_client.hardware import get_static_device_info
from deebot_client.models import DeviceInfo
from deebot_client.mqtt_client import MqttClient, MqttConfiguration, SubscriberInfo
from tests.commands.json import assert_command
from tests.helpers import get_request_json, get_success_body


@pytest.mark.parametrize("device_class", ["twunby", "298z64"])
async def test_auto_empty_details_only_on_supported_profile(device_class: str) -> None:
    data = {"enable": 1, "frequency": "smart", "intensity": 0, "status": 1}
    response, firmware = get_request_json(get_success_body(data))
    standard = AutoEmptyEvent(True, Frequency.SMART)
    expected = (
        (firmware, standard, AutoEmptyDetailsEvent(True, "smart", 0, 1))
        if device_class == "298z64"
        else (firmware, standard)
    )
    await assert_command(GetAutoEmpty(), response, expected, device_class=device_class)


async def test_native_manual_frequency_not_added_to_shared_enum() -> None:
    assert "manual" not in {frequency.value for frequency in Frequency}
    response, firmware = get_request_json(
        get_success_body({"enable": 0, "frequency": "manual", "intensity": 1})
    )
    await assert_command(
        GetAutoEmpty(),
        response,
        (firmware, AutoEmptyEvent(False), AutoEmptyDetailsEvent(False, "manual", 1)),
        device_class="298z64",
    )


@pytest.mark.parametrize("device_class", ["twunby", "298z64"])
async def test_auto_empty_mqtt_only_for_supported_profile(device_class: str) -> None:
    assert not issubclass(SetAutoEmpty, CommandMqttP2P)
    assert SetAutoEmpty.NAME not in COMMANDS_WITH_MQTT_P2P_HANDLING[DataType.JSON]
    info = await get_static_device_info(device_class)
    assert info is not None
    bus = Mock(spec_set=EventBus)
    bus.capabilities = info.capabilities
    client = MqttClient(
        MqttConfiguration(
            hostname="localhost", port=1883, ssl_context=None, device_id="test"
        ),
        Mock(spec_set=Authenticator),
    )
    client._subscriptions["did"] = SubscriberInfo(
        Mock(spec=DeviceInfo, static=info), bus, Mock()
    )
    topic = [
        "iot",
        "p2p",
        "setAutoEmpty",
        "user",
        "class",
        "res",
        "did",
        device_class,
        "res",
        "q",
        "req",
        "j",
    ]
    client._handle_p2p(
        topic, b'{"body":{"data":{"enable":1,"frequency":"smart","intensity":0}}}'
    )
    if device_class == "298z64":
        assert isinstance(
            client._received_p2p_commands["req"], SetAutoEmptyWithIntensity
        )
    else:
        assert not client._received_p2p_commands
    topic[3:9] = topic[6:9] + topic[3:6]
    topic[9] = "p"
    client._handle_p2p(topic, b'{"body":{"code":0,"msg":"ok"}}')
    if device_class == "298z64":
        bus.request_refresh.assert_called_once_with(AutoEmptyDetailsEvent)
    else:
        bus.request_refresh.assert_not_called()
        bus.notify.assert_not_called()
    assert not client._received_p2p_commands


async def test_intensity_capability() -> None:
    """Expose the native levels without changing the existing frequency setter."""
    info = await get_static_device_info("298z64")
    assert info is not None
    assert info.capabilities.station is not None
    cap = info.capabilities.station.auto_empty_details
    assert isinstance(cap, CapabilitySetTypes)
    assert cap.types == (0, 1)
    for level in cap.types:
        command = cap.set(level)
        assert isinstance(command, SetAutoEmptyIntensity)
        assert command._intensity == level
        assert command._args == {}
