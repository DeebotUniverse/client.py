"""Realtime area map notifications."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import orjson

from deebot_client.events.map import RealtimeAreasEvent
from deebot_client.message import HandlingResult, MessageBodyDataDict
from deebot_client.rs.util import decompress_base64_data

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


def _flatten_areas(info: Any) -> list[str]:
    if isinstance(info, list):
        return [area for item in info for area in _flatten_areas(item)]
    if isinstance(info, str) and info:
        return [info]
    return []


class OnRealtimeAreas(MessageBodyDataDict):
    """Realtime area outline notification."""

    NAME = "onRealtimeAreas"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        if not (map_id := data.get("mid")):
            return HandlingResult.analyse()
        info = data.get("info")
        if isinstance(info, str) and info:
            info = orjson.loads(decompress_base64_data(info).decode())
        event_bus.notify(RealtimeAreasEvent(map_id, _flatten_areas(info)))
        return HandlingResult.success()
