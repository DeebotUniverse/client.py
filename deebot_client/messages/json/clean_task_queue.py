"""Native clean task queue messages."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import orjson

from deebot_client.events import CleanTaskQueueEvent
from deebot_client.message import HandlingResult, MessageBodyDataDict
from deebot_client.rs.util import decompress_base64_data

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class OnCleanTaskQueue(MessageBodyDataDict):
    """Read the native queue, preserving native task states and order."""

    NAME = "onCleanTaskQueue"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        queue = (
            []
            if data["infoSize"] <= 2
            else orjson.loads(decompress_base64_data(data["info"]).decode())
        )
        for task in queue:
            if isinstance(task.get("content"), list):
                task["content"].sort(key=lambda item: item.get("order") or 0)
        event_bus.notify(CleanTaskQueueEvent(queue))
        return HandlingResult.success()
