"""Efficiency mode event module."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum, unique

from .base import Event


@unique
class EfficiencyMode(IntEnum):
    """Enum class for all possible efficiency modes."""

    STANDARD_MODE = 0
    ENERGY_EFFICIENT_MODE = 1


@unique
class CustomAreaMode(IntEnum):
    """Native custom area cleaning efficiency."""

    STANDARD = 0
    DETAILED = 1
    FAST = 2


@dataclass(frozen=True)
class CustomAreaModeEvent(Event):
    """Native custom area efficiency mode."""

    mode: CustomAreaMode


@dataclass(frozen=True)
class EfficiencyModeEvent(Event):
    """Efficiency mode event representation."""

    efficiency: EfficiencyMode
