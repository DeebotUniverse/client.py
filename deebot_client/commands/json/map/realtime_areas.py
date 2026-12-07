"""Realtime area map command."""

from __future__ import annotations

from deebot_client.commands.json.common import JsonGetCommand
from deebot_client.messages.json.map.realtime_areas import OnRealtimeAreas


class GetRealtimeAreas(JsonGetCommand, OnRealtimeAreas):
    """Read the realtime room outlines."""

    NAME = "getRealtimeAreas"

    def __init__(self, map_id: str) -> None:
        super().__init__({"mid": map_id})
