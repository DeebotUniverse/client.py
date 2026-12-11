from __future__ import annotations

import base64

import orjson
import pytest

from deebot_client.commands.json import GetNetInfo, GetNetInfoLegacy
from deebot_client.commands.json.network import (
    AddWifiNetwork,
    DeleteWifiNetwork,
    GetDeviceInfo,
    GetWifiList,
    GetWifiScanList,
    SetWifiList,
)
from deebot_client.events import NetworkInfoEvent
from deebot_client.events.network import (
    FirmwareDetailsEvent,
    WifiListEvent,
    WifiScanEvent,
)
from tests.commands.json import assert_command, assert_execute_command
from tests.helpers import (
    get_request_json,
    get_success_body,
)


async def test_GetNetInfo() -> None:
    json, firmware_event = get_request_json(
        get_success_body(
            {
                "ip": "192.168.1.100",
                "ssid": "WLAN",
                "rssi": "-61",
                "wkVer": "0.1.2",
                "mac": "AA:BB:CC:DD:EE:FF",
            }
        )
    )
    await assert_command(
        GetNetInfo(),
        json,
        (
            firmware_event,
            NetworkInfoEvent(
                ip="192.168.1.100", ssid="WLAN", rssi=-61, mac="AA:BB:CC:DD:EE:FF"
            ),
        ),
    )


async def test_GetNetInfoRSSIdot() -> None:
    json, firmware_event = get_request_json(
        get_success_body(
            {
                "ip": "192.168.1.100",
                "ssid": "WLAN",
                "rssi": "42.",
                "wkVer": "0.1.2",
                "mac": "AA:BB:CC:DD:EE:FF",
            }
        )
    )
    await assert_command(
        GetNetInfo(),
        json,
        (
            firmware_event,
            NetworkInfoEvent(
                ip="192.168.1.100", ssid="WLAN", rssi=42, mac="AA:BB:CC:DD:EE:FF"
            ),
        ),
    )


async def test_GetNetInfoLegacy() -> None:
    json = {
        "ret": "ok",
        "resp": {
            "ret": "ok",
            "s": "WLAN",
            "p": "",
            "wi": "192.168.1.100",
            "wm": "AA:BB:CC:DD:EE:FF",
            "st": "-61",
        },
        "id": "qvHH",
        "payloadType": "j",
    }
    await assert_command(
        GetNetInfoLegacy(),
        json,
        NetworkInfoEvent(
            ip="192.168.1.100", ssid="WLAN", rssi=-61, mac="AA:BB:CC:DD:EE:FF"
        ),
    )


@pytest.mark.parametrize("state", ["ok", 1])
async def test_saved_wifi_without_credentials(state: str | int) -> None:
    public = {"ssid": "TGFibw==", "rssi": -55, "ip": "192.0.2.1", "wifi_status": 2}
    response, firmware = get_request_json(
        get_success_body(
            {
                "state": state,
                "list": [
                    {
                        **public,
                        "password": "synthetic-secret",
                        "realPwd": "synthetic-clear",
                    }
                ],
            }
        )
    )
    await assert_command(
        GetWifiList(),
        response,
        (firmware, WifiListEvent(state, [public])),
        device_class="298z64",
    )


async def test_device_info_bundle() -> None:
    command = GetDeviceInfo()
    assert command._args == ["getWifiList", "getFWInfo"]
    response, firmware = get_request_json(
        get_success_body(
            {
                "getFWInfo": {
                    "code": 0,
                    "data": {
                        "fw_ver": "1.75.1",
                        "ai_ver": "1.0",
                        "mac": "00:00:00:00:00:00",
                    },
                },
                "getWifiList": {
                    "code": 0,
                    "data": {
                        "state": "ok",
                        "list": [{"ssid": "TGFibw==", "password": "synthetic-secret"}],
                    },
                },
            }
        )
    )
    await assert_command(
        command,
        response,
        (
            firmware,
            FirmwareDetailsEvent("1.75.1", "1.0", "00:00:00:00:00:00"),
            WifiListEvent("ok", [{"ssid": "TGFibw=="}]),
        ),
        device_class="298z64",
    )


async def test_device_info_partial_result() -> None:
    response, firmware = get_request_json(
        get_success_body(
            {
                "getFWInfo": {"code": 0, "data": {"ver": "1.75.1"}},
                "getWifiList": {"code": 500},
            }
        )
    )
    await assert_command(
        GetDeviceInfo(),
        response,
        (firmware, FirmwareDetailsEvent("1.75.1", None, None)),
        device_class="298z64",
    )


@pytest.mark.parametrize("empty", [True, False])
async def test_wifi_scan(empty: bool) -> None:
    records = (
        [] if empty else [{"ssid": "Réseau", "bssid": "00:00:00:00:00:00", "rssi": -53}]
    )
    encoded = base64.b64encode(orjson.dumps(records)).decode()
    response, firmware = get_request_json(get_success_body({"base64": encoded}))
    await assert_command(
        GetWifiScanList(),
        response,
        (firmware, WifiScanEvent(records)),
        device_class="298z64",
    )


async def test_native_add_wifi_network() -> None:
    command = AddWifiNetwork("Réseau", "synthetic-encrypted")
    await assert_execute_command(
        command,
        {
            "action": "add",
            "ssid": base64.b64encode("Réseau".encode()).decode(),
            "password": "synthetic-encrypted",
        },
    )
    assert "synthetic-encrypted" not in repr(command)


async def test_native_delete_wifi_network() -> None:
    await assert_execute_command(
        DeleteWifiNetwork("VGVzdA=="),
        {
            "action": "del",
            "ssid": "VGVzdA==",
        },
    )


def test_native_wifi_mqtt() -> None:
    assert SetWifiList.create_from_mqtt(
        b'{"body":{"data":{"action":"del","ssid":"VGVzdA=="}}}'
    ) == DeleteWifiNetwork("VGVzdA==")
