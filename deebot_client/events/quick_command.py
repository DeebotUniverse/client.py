"""Native scenario target and room parameter models."""

from __future__ import annotations

from dataclasses import dataclass

from .fan_speed import FanSpeedLevel
from .work_mode import WorkMode


@dataclass(frozen=True)
class QuickCleanTarget:
    """One native ordered quick command selection."""

    kind: str
    id: str
    geometry: str
    count: int
    speed: int
    water: int | str
    mode: int
    sweep: int | str
    pet: int = 0

    def encode(self) -> str:
        """Serialize the nine native fields."""
        return ",".join(
            str(value)
            for value in (
                self.kind,
                self.id,
                self.geometry,
                self.count,
                self.speed,
                self.water,
                self.mode,
                self.sweep,
                self.pet,
            )
        )


@dataclass(frozen=True)
class RoomCleaningParameters:
    """Semantic room settings for the native T90S scenario editor."""

    room_id: int
    passes: int
    suction: str
    workmode: str
    water: int

    def to_target(self) -> QuickCleanTarget:
        """Validate supported settings and build the native room target."""
        if type(self.room_id) is not int or self.room_id < 0:
            raise ValueError("Invalid room ID")
        if type(self.passes) is not int or self.passes not in (1, 2):
            raise ValueError("Invalid pass count")
        if type(self.water) is not int or not 1 <= self.water <= 50:
            raise ValueError("Invalid water level")
        try:
            speed = FanSpeedLevel[self.suction.upper()]
            mode = WorkMode[self.workmode.upper()]
        except (KeyError, AttributeError) as err:
            raise ValueError("Invalid cleaning mode or suction") from err
        if mode == WorkMode.MOP or (
            mode == WorkMode.MOP_AFTER_VACUUM and self.passes != 1
        ):
            raise ValueError("Unsupported work mode or pass count")
        return QuickCleanTarget(
            "1",
            str(self.room_id),
            "",
            self.passes,
            speed.value,
            self.water,
            mode.value,
            0,
            0,
        )

    @classmethod
    def from_target(cls, value: str) -> RoomCleaningParameters:
        """Decode only a room target that can be represented exactly."""
        kind, room_id, geometry, count, speed, water, mode, sweep, pet = value.split(
            ","
        )
        if (kind, geometry, sweep, pet) != ("1", "", "0", "0"):
            raise ValueError("Unsupported room target")
        result = cls(
            int(room_id),
            int(count),
            FanSpeedLevel(int(speed)).name.lower(),
            WorkMode(int(mode)).name.lower(),
            int(water),
        )
        if result.to_target().encode() != value:
            raise ValueError("Noncanonical room target")
        return result
