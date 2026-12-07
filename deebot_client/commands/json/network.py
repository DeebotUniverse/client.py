"""Network commands."""

from __future__ import annotations

from base64 import b64encode
from typing import TYPE_CHECKING, Any

from deebot_client.command import CommandWithMessageHandling
from deebot_client.events import NetworkInfoEvent
from deebot_client.events.network import WifiListEvent
from deebot_client.message import (
    HandlingResult,
    HandlingState,
    MessageBodyDataDict,
    MessageDictOrJson,
)
from deebot_client.messages.json.info import handle_info_bundle
from deebot_client.messages.json.network import OnWifiScanList

from .common import (
    ExecuteCommand,
    JsonCommand,
    JsonCommandMqttP2P,
    JsonCommandWithMessageHandling,
    JsonGetCommand,
)

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetNetInfo(JsonCommandWithMessageHandling, MessageBodyDataDict):
    """Get network info command."""

    NAME = "getNetInfo"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        event_bus.notify(
            NetworkInfoEvent(
                ip=data["ip"],
                ssid=data["ssid"],
                rssi=int(float(data["rssi"])),
                mac=data["mac"],
            )
        )
        return HandlingResult.success()


class GetNetInfoLegacy(JsonCommand, CommandWithMessageHandling, MessageDictOrJson):
    """Get network info command."""

    NAME = "GetNetInfo"

    @classmethod
    def _handle_dict(
        cls, event_bus: EventBus, message: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        event_bus.notify(
            NetworkInfoEvent(
                ip=message.get("wi", ""),
                ssid=message.get("s", ""),
                rssi=int(message.get("st", "0")),
                mac=message.get("wm", ""),
            )
        )
        return HandlingResult.success()


def _handle_wifi_list(event_bus: EventBus, data: dict[str, Any]) -> HandlingResult:
    state = data.get("state")
    networks = data.get("list")
    if state not in ("ok", 1) or not isinstance(networks, list):
        return HandlingResult.analyse()
    if not all(isinstance(item, dict) for item in networks):
        return HandlingResult.analyse()
    event_bus.notify(
        WifiListEvent(
            state,
            [
                {
                    key: item[key]
                    for key in ("ssid", "rssi", "ip", "wifi_status")
                    if key in item
                }
                for item in networks
            ],
        )
    )
    return HandlingResult.success()


class GetWifiList(JsonGetCommand):
    """Read the saved Wi-Fi networks without exposing passwords in the event."""

    NAME = "getWifiList"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        return _handle_wifi_list(event_bus, data)


class GetDeviceInfo(JsonGetCommand):
    """Read the firmware and saved networks using the H5 getInfo bundle."""

    NAME = "getInfo"

    def __init__(self) -> None:
        super().__init__(["getWifiList", "getFWInfo"])

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        return handle_info_bundle(event_bus, data)


class GetWifiScanList(JsonGetCommand, OnWifiScanList):
    """Request a Wi-Fi scan explicitly."""

    NAME = "getWifiScanList"


class SetWifiList(ExecuteCommand, JsonCommandMqttP2P):
    """Change saved networks using an explicitly supplied native payload."""

    NAME = "setWifiList"

    def __init__(self, data: dict[str, Any]) -> None:
        super().__init__(data)

    def __repr__(self) -> str:
        """Do not include credential material in command representations."""
        return f"<{self.__class__.__name__}>"

    @classmethod
    def _create_from_mqtt(cls, data: dict[str, Any]) -> SetWifiList:
        return SetWifiList(data)

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        if self.handle(event_bus, response).state == HandlingState.SUCCESS:
            event_bus.request_refresh(WifiListEvent)


class AddWifiNetwork(SetWifiList):
    """Add a network with a password already encrypted by the native provider."""

    def __init__(self, ssid: str, encrypted_password: str) -> None:
        super().__init__(
            {
                "action": "add",
                "ssid": b64encode(ssid.encode()).decode("ascii"),
                "password": encrypted_password,
            }
        )


class DeleteWifiNetwork(SetWifiList):
    """Remove a selected saved network by its native encoded SSID."""

    def __init__(self, encoded_ssid: str) -> None:
        super().__init__({"action": "del", "ssid": encoded_ssid})
