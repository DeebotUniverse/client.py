"""Base station event module."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum, unique
from typing import Any

from .base import Event as _Event, ValueEvent

__all__ = ["State", "StationEvent"]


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
class WorkStateEvent(_Event):
    """Native work state, distinct from the projected robot and station states."""

    data: dict[str, Any]

    @property
    def paused(self) -> bool:
        """Whether the native operation is paused."""
        return self.data.get("paused") == 1

    @property
    def robot(self) -> dict[str, Any]:
        """Native robot state record."""
        return dict(self.data["robotState"])

    @property
    def station(self) -> dict[str, Any]:
        """Native station state record."""
        return dict(self.data["stationState"])

    @staticmethod
    def _identifier(value: object) -> str | None:
        if type(value) is int:
            return str(value) if value > 0 else None
        if isinstance(value, str) and value.strip():
            return value
        return None

    @property
    def cleaning_id(self) -> str | None:
        """Return the identity of the active cleaning mission, if reported."""
        robot = self.data.get("robotState", {})
        if not isinstance(robot, dict) or robot.get("state") != "cleaning":
            return None
        clean = robot.get("cleanState", {})
        return self._identifier(clean.get("cid")) if isinstance(clean, dict) else None

    @property
    def scenario_id(self) -> str | None:
        """Return the native scenario ID during scenario cleaning."""
        robot = self.data.get("robotState", {})
        if not isinstance(robot, dict) or robot.get("state") != "cleaning":
            return None
        clean = robot.get("cleanState", {})
        if not isinstance(clean, dict) or clean.get("type") != "qcClean":
            return None
        return self._identifier(clean.get("qcCleanId"))


@dataclass(frozen=True)
class ChargeStateEvent(_Event):
    """Native charging observation (0 away, 1 charging, 2 docked)."""

    is_charging: int
    charge_rate: int | None = None
    mode: str | None = None


@dataclass(frozen=True)
class StationInfoEvent(_Event):
    """Native station descriptor."""

    data: dict[str, Any]


class DryingDurationEvent(ValueEvent[int]):
    """Drying duration in minutes."""
