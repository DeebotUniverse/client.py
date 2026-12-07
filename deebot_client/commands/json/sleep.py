"""Robot sleep state command."""

from __future__ import annotations

from deebot_client.events import SleepEvent

from .common import GetEnableCommand


class GetSleep(GetEnableCommand):
    """Read the robot sleep state."""

    NAME = "getSleep"
    EVENT_TYPE = SleepEvent
