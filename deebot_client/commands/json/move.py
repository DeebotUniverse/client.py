"""Native directional movement commands."""

from __future__ import annotations

from enum import StrEnum, unique

from .common import ExecuteCommand


@unique
class MoveDirection(StrEnum):
    """Native movement directions."""

    FORWARD = "forward"
    BACKWARD = "backward"
    LEFT = "turnLeft"
    RIGHT = "turnRight"
    STOP = "stop"


class Move(ExecuteCommand):
    """Send one directional movement or stop request."""

    NAME = "move"

    def __init__(self, direction: MoveDirection) -> None:
        data: dict[str, str | int] = {"act": direction.value}
        if direction != MoveDirection.STOP:
            data["a"] = (
                0
                if direction in (MoveDirection.FORWARD, MoveDirection.BACKWARD)
                else 105
            )
        super().__init__(data)
