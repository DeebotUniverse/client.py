"""Native Wi-Fi scan notifications."""

from __future__ import annotations

import base64
from binascii import Error
from contextlib import suppress
from typing import TYPE_CHECKING, Any
from urllib.parse import unquote

import orjson

from deebot_client.events.network import FirmwareDetailsEvent, WifiScanEvent
from deebot_client.message import HandlingResult, MessageBodyDataDict

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class OnWifiScanList(MessageBodyDataDict):
    """Decode the native base64-encoded scan list."""

    NAME = "onWifiScanList"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        encoded = data.get("base64")
        if not isinstance(encoded, str):
            return HandlingResult.analyse()
        try:
            decoded = base64.b64decode(encoded).decode()
            if "\\x" in decoded:
                with suppress(UnicodeError):
                    decoded = unquote(decoded.replace("\\x", "%"), errors="strict")
            networks = orjson.loads(decoded)
        except Error, UnicodeError, orjson.JSONDecodeError:
            return HandlingResult.analyse()
        if not isinstance(networks, list) or not all(
            isinstance(item, dict) for item in networks
        ):
            return HandlingResult.analyse()
        event_bus.notify(
            WifiScanEvent(
                [
                    {key: item[key] for key in ("ssid", "bssid", "rssi") if key in item}
                    for item in networks
                ]
            )
        )
        return HandlingResult.success()


class OnFWInfo(MessageBodyDataDict):
    """Native firmware detail notification."""

    NAME = "onFWInfo"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(
            FirmwareDetailsEvent(
                data.get("ver") or data.get("fw_ver"),
                data.get("ai_ver"),
                data.get("mac"),
            )
        )
        return HandlingResult.success()
