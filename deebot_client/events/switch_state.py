"""Named switch state."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum, unique
from typing import Any

from .base import Event


@unique
class CarpetStrategy(IntEnum):
    """Native carpet cleaning strategy."""

    AS_FLOOR = 0
    VACUUM_ONLY = 1
    CROSS_ONLY = 2
    AVOID = 3


@unique
class DetergentConcentration(IntEnum):
    """Native detergent concentration."""

    STANDARD = 0
    HIGH = 1


@dataclass(frozen=True)
class SwitchStateEvent(Event):
    """Native switch values, including fields not yet mapped to a capability."""

    values: dict[str, Any]

    def _enabled(self, key: str) -> bool | None:
        value = self.values.get(key)
        return bool(value) if type(value) is int and value in (0, 1) else None

    @property
    def carpet_strategy(self) -> CarpetStrategy | None:
        """Return the reported carpet strategy."""
        value = self.values.get("carpetDefaultSetting")
        if type(value) is int and value in (0, 1, 2, 3):
            return CarpetStrategy(value)
        return None

    @property
    def carpet_first(self) -> bool | None:
        """Return whether carpets are cleaned first."""
        return self._enabled("carpetCleaningFirst")

    @property
    def carpet_fine(self) -> bool | None:
        """Return whether carpets receive intensive cleaning."""
        return self._enabled("carpetCleaningFine")

    @property
    def carpet_tassel(self) -> bool | None:
        """Return the carpet tassel setting."""
        return self._enabled("carpetTassel")

    @property
    def floor_direction(self) -> bool | None:
        """Return whether cleaning follows the floor direction."""
        return self._enabled("floorDirectionClean")

    @property
    def dust_box_drying(self) -> bool | None:
        """Return whether dust box drying is enabled."""
        return self._enabled("dustBoxDrying")

    @property
    def pet_presence(self) -> bool | None:
        """Return the reported pet-presence setting."""
        return self._enabled("homePet")

    @property
    def stain_detection(self) -> bool | None:
        """Return the reported stain detection setting."""
        return self._enabled("aistain")

    @property
    def detergent_concentration(self) -> DetergentConcentration | None:
        """Return the reported detergent concentration."""
        value = self.values.get("disinfectantConcentration")
        if type(value) is int and value in (0, 1):
            return DetergentConcentration(value)
        return None
