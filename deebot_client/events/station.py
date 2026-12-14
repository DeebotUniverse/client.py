"""Base station event module."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum, unique

from .base import Event as _Event

__all__ = ["State", "StationErrorEvent", "StationEvent"]


@unique
class State(IntEnum):
    """Enum class for all possible base station statuses."""

    IDLE = 0
    EMPTYING_DUSTBIN = 1
    WASHING_MOP = 2
    DRYING_MOP = 3


@dataclass(frozen=True)
class StationEvent(_Event):
    """Base Station Event representation."""

    state: State


@dataclass(frozen=True)
class StationErrorEvent(_Event):
    """Base station error event representation.

    Contains the error codes currently reported by the station,
    e.g. 302 (dirty water tank full) or 322 (clean water tank empty).
    An empty list means the station reports no errors.
    """

    codes: list[int]
