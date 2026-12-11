"""Check native wash settings against the standard T90 contract."""

from __future__ import annotations

from unittest.mock import Mock

import pytest

from deebot_client.authentication import Authenticator
from deebot_client.commands import COMMANDS_WITH_MQTT_P2P_HANDLING
from deebot_client.commands.json.mop_auto_wash_frequency import (
    GetMopAutoWashFrequency,
    SetMopAutoWashFrequency,
    SetNativeWashInfo,
)
from deebot_client.const import DataType
from deebot_client.event_bus import EventBus
from deebot_client.events.mop_auto_wash_frequency import (
    MopAutoWashFrequencyEvent,
    WashInfoEvent,
)
from deebot_client.hardware import get_static_device_info
from deebot_client.models import DeviceInfo
from deebot_client.mqtt_client import MqttClient, MqttConfiguration, SubscriberInfo
from tests.commands.json import assert_command
from tests.helpers import get_request_json, get_success_body


@pytest.mark.parametrize("device_class", ["twunby", "298z64"])
async def test_wash_details_only_on_supported_profile(device_class: str) -> None:
    data = {"interval": 20, "wiseMode": 2, "dryMop": 0}
    response, firmware = get_request_json(get_success_body(data))
    standard = MopAutoWashFrequencyEvent(20)
    expected = (
        (firmware, WashInfoEvent(data), standard)
        if device_class == "298z64"
        else (firmware, standard)
    )
    await assert_command(
        GetMopAutoWashFrequency(), response, expected, device_class=device_class
    )


@pytest.mark.parametrize("device_class", ["twunby", "298z64"])
async def test_wash_mqtt_selects_native_variant(device_class: str) -> None:
    assert (
        COMMANDS_WITH_MQTT_P2P_HANDLING[DataType.JSON]["setWashInfo"]
        is SetMopAutoWashFrequency
    )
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
        "setWashInfo",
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
    payload = b'{"body":{"data":{"interval":15,"wiseMode":0}}}'
    client._handle_p2p(topic, payload)
    assert type(client._received_p2p_commands["req"]) is (
        SetNativeWashInfo if device_class == "298z64" else SetMopAutoWashFrequency
    )
    topic[3:9] = topic[6:9] + topic[3:6]
    topic[9] = "p"
    client._handle_p2p(topic, b'{"body":{"code":0,"msg":"ok"}}')
    if device_class == "298z64":
        bus.request_refresh.assert_called_once_with(WashInfoEvent)
        bus.notify.assert_not_called()
    else:
        bus.request_refresh.assert_not_called()
        bus.notify.assert_called_once_with(MopAutoWashFrequencyEvent(15))
    assert not client._received_p2p_commands
