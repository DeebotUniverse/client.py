"""Network info event module."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .base import Event


@dataclass(frozen=True)
class NetworkInfoEvent(Event):
    """Network info event representation."""

    ip: str
    ssid: str
    rssi: int
    mac: str


@dataclass(frozen=True)
class FirmwareDetailsEvent(Event):
    """Native device firmware details, independent of the response header."""

    version: str | None
    ai_version: str | None
    mac: str | None


@dataclass(frozen=True)
class WifiListEvent(Event):
    """Saved networks without credential material."""

    state: str | int
    networks: list[dict[str, Any]]


@dataclass(frozen=True)
class WifiScanEvent(Event):
    """Networks returned by a native scan."""

    networks: list[dict[str, Any]]
