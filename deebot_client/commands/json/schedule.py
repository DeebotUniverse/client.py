"""Native cleaning schedule commands."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import orjson

from deebot_client.events import NextScheduleEvent, ScheduleEvent
from deebot_client.message import HandlingResult, HandlingState, MessageBodyDataList
from deebot_client.messages.json.schedule import OnNextSchedule

from .common import ExecuteCommand, JsonCommandMqttP2P, JsonCommandWithMessageHandling

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetSchedule(JsonCommandWithMessageHandling, MessageBodyDataList):
    """Read native schedules."""

    NAME = "getSched_V2"

    def __init__(self) -> None:
        super().__init__({"type": 0})

    @classmethod
    def _handle_body_data_list(
        cls, event_bus: EventBus, data: list[Any]
    ) -> HandlingResult:
        event_bus.notify(ScheduleEvent(data))
        return HandlingResult.success()


class GetNextSchedule(JsonCommandWithMessageHandling, OnNextSchedule):
    """Read upcoming schedules."""

    NAME = "getNextSched"


class SetSchedule(ExecuteCommand, JsonCommandMqttP2P):
    """Apply a native schedule change."""

    NAME = "setSched_V2"

    def __init__(self, data: dict[str, Any]) -> None:
        super().__init__(dict(data))

    @classmethod
    def _create_from_mqtt(cls, data: dict[str, Any]) -> SetSchedule:
        return cls(data)

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        if self.handle(event_bus, response).state == HandlingState.SUCCESS:
            event_bus.request_refresh(ScheduleEvent)
            event_bus.request_refresh(NextScheduleEvent)


@dataclass(frozen=True)
class ScheduleDefinition:
    """Native schedule time, repeat mask and cleaning content."""

    hour: int
    minute: int
    repeat: str
    content: dict[str, Any]
    map_id: str | None = None
    name: str | None = None
    send_type: int | None = None
    send_ts: int | str | None = None


class SaveSchedule(SetSchedule):
    """Create or edit a cleaning schedule as in the H5 editor."""

    def __init__(
        self, definition: ScheduleDefinition, sid: str | int | None = None
    ) -> None:
        data: dict[str, Any] = {
            "enable": 1,
            "repeat": definition.repeat,
            "act": "add" if sid is None else "mod",
            "hour": definition.hour,
            "minute": definition.minute,
            "content": {
                "name": "clean",
                "jsonStr": orjson.dumps(
                    {"router": "plan", "content": definition.content}
                ).decode(),
            },
        }
        if sid is not None:
            data["sid"] = sid
        if definition.map_id is not None:
            data["mid"] = definition.map_id
        if definition.name is not None and definition.content.get("type") == "qcClean":
            data["name"] = definition.name
        if definition.content.get("type") == "aiQcClean":
            if definition.send_type is not None:
                data["sendType"] = definition.send_type
            if definition.send_ts is not None:
                data["sendTs"] = definition.send_ts
        super().__init__(data)


class SetScheduleEnabled(SetSchedule):
    """Change activation while preserving the entire native schedule."""

    def __init__(self, schedule: dict[str, Any], enable: bool) -> None:
        super().__init__({**schedule, "enable": int(enable), "act": "mod"})


class SkipScheduleOnce(SetSchedule):
    """Suspend one occurrence of a recurring native schedule."""

    def __init__(self, schedule: dict[str, Any]) -> None:
        repeat = schedule.get("repeat")
        if not isinstance(repeat, str) or "1" not in repeat:
            msg = "Only recurring schedules can skip one occurrence"
            raise ValueError(msg)
        super().__init__({**schedule, "enable": 2, "act": "mod"})


class DeleteSchedule(SetSchedule):
    """Delete a native schedule."""

    def __init__(self, sid: str | int) -> None:
        super().__init__({"act": "del", "sid": sid})
