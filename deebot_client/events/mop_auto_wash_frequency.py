"""Mop Auto-Wash Frequency event module."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum, unique
from typing import Any

from .base import Event, ValueEvent


@dataclass(frozen=True)
class MopAutoWashFrequencyEvent(ValueEvent[int]):
    """Mop Auto-Wash Frequency event representation."""


@unique
class WashMode(IntEnum):
    """Native mop washing mode."""

    ECO = 0
    STANDARD = 1
    DEEP = 2
    SMART_HOT_WATER = 3


@unique
class WashFrequencyMode(IntEnum):
    """Native mop washing frequency mode."""

    TIME = 0
    AREA = 1
    SMART = 2


@dataclass(frozen=True)
class WashInfoEvent(Event):
    """Native wash settings, including independently reported fields."""

    data: dict[str, Any]

    @property
    def mode(self) -> WashMode | None:
        """Return the reported washing mode."""
        value = self.data.get("mode")
        if type(value) is int and value in (0, 1, 2, 3):
            return WashMode(value)
        return None

    @property
    def frequency_mode(self) -> WashFrequencyMode | None:
        """Return the reported washing frequency mode."""
        value = self.data.get("wiseMode")
        if type(value) is int and value in (0, 1, 2):
            return WashFrequencyMode(value)
        return None
