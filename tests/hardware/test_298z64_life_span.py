"""Verify the additional JSON components without extending the XML enum."""

from __future__ import annotations

from unittest.mock import Mock

import pytest

from deebot_client.authentication import Authenticator
from deebot_client.commands import COMMANDS_WITH_MQTT_P2P_HANDLING
from deebot_client.commands.json.life_span import (
    GetLifeSpan,
    ResetJsonLifeSpan,
    ResetLifeSpan,
)
from deebot_client.const import DataType
from deebot_client.event_bus import EventBus
from deebot_client.events import JsonLifeSpan, LifeSpan, LifeSpanEvent
from deebot_client.hardware import get_static_device_info
from deebot_client.models import DeviceInfo
from deebot_client.mqtt_client import MqttClient, MqttConfiguration, SubscriberInfo
from tests.commands.json import assert_command, assert_execute_command
from tests.helpers import get_request_json, get_success_body


@pytest.mark.parametrize("component", list(JsonLifeSpan))
@pytest.mark.parametrize("device_class", ["twunby", "298z64"])
async def test_native_consumable_only_when_declared(
    component: JsonLifeSpan, device_class: str
) -> None:
    data = [
        {"type": "brush", "left": 50, "total": 100},
        {"type": component.value, "left": 25, "total": 100},
    ]
    response, firmware = get_request_json(get_success_body(data))
    standard = LifeSpanEvent(LifeSpan.BRUSH, 50, 50)
    expected = (
        (firmware, standard, LifeSpanEvent(component, 25, 25))
        if device_class == "298z64"
        else (firmware, standard)
    )
    await assert_command(
        GetLifeSpan([LifeSpan.BRUSH, component]),
        response,
        expected,
        device_class=device_class,
    )


@pytest.mark.parametrize("component", list(JsonLifeSpan))
async def test_native_reset_payload(component: JsonLifeSpan) -> None:
    assert component.value not in {item.value for item in LifeSpan}
    await assert_execute_command(
        ResetJsonLifeSpan(component), {"type": component.value}
    )


@pytest.mark.parametrize("device_class", ["twunby", "298z64"])
@pytest.mark.parametrize("component", list(JsonLifeSpan))
async def test_native_reset_mqtt(device_class: str, component: JsonLifeSpan) -> None:
    assert (
        COMMANDS_WITH_MQTT_P2P_HANDLING[DataType.JSON]["resetLifeSpan"] is ResetLifeSpan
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
        "resetLifeSpan",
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
    payload = ('{"body":{"data":{"type":"' + component.value + '"}}}').encode()
    client._handle_p2p(topic, payload)
    if device_class == "298z64":
        assert type(client._received_p2p_commands["req"]) is ResetJsonLifeSpan
    else:
        assert not client._received_p2p_commands
    topic[3:9] = topic[6:9] + topic[3:6]
    topic[9] = "p"
    client._handle_p2p(topic, b'{"body":{"code":0,"msg":"ok"}}')
    if device_class == "298z64":
        bus.request_refresh.assert_called_once_with(LifeSpanEvent)
    else:
        bus.request_refresh.assert_not_called()
    assert not client._received_p2p_commands


async def test_optional_strainer_is_not_polled_but_remains_decodable() -> None:
    """Keep the native component available without assuming an enabled AWD module."""
    info = await get_static_device_info("298z64")
    assert info is not None
    capability = info.capabilities.life_span
    assert LifeSpan.STRAINER not in capability.types
    assert capability.get == [GetLifeSpan(capability.types)]
    response, firmware = get_request_json(
        get_success_body([{"type": "strainer", "left": 1800, "total": 1800}])
    )
    await assert_command(
        GetLifeSpan([LifeSpan.STRAINER]),
        response,
        (firmware, LifeSpanEvent(LifeSpan.STRAINER, 100, 1800)),
        device_class="298z64",
    )
    await assert_execute_command(
        ResetJsonLifeSpan(LifeSpan.STRAINER), {"type": "strainer"}
    )
