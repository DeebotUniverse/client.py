"""Native quick commands."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict, cast

from deebot_client.events import QuickCommandEvent
from deebot_client.events.quick_command import QuickCleanTarget
from deebot_client.message import HandlingResult, HandlingState, MessageBodyDataList

from .common import ExecuteCommand, JsonCommandMqttP2P, JsonCommandWithMessageHandling

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus
    from deebot_client.events.quick_command import RoomCleaningParameters


__all__ = [
    "CleanQuickCommand",
    "DeleteQuickCommand",
    "GetQuickCommand",
    "QuickCleanTarget",
    "QuickCommandDefinition",
    "QuickCommandEdit",
    "SaveQuickCommand",
    "SetQuickCommand",
    "SortQuickCommands",
]


class QuickCommandEdit(TypedDict):
    """Native quick command change."""

    act: str
    mid: str
    qcid: NotRequired[str]
    type: NotRequired[int]
    name: NotRequired[str]
    icon: NotRequired[str]
    content: NotRequired[str]
    sched: NotRequired[list[Any]]
    sort: NotRequired[str]
    fromAiRecommend: NotRequired[int]


class GetQuickCommand(JsonCommandWithMessageHandling, MessageBodyDataList):
    """Read the native scenario lists."""

    NAME = "getQuickCommand"

    def __init__(self) -> None:
        super().__init__({"type": "1,2"})

    @classmethod
    def _handle_body_data_list(
        cls, event_bus: EventBus, data: list[Any]
    ) -> HandlingResult:
        event_bus.notify(QuickCommandEvent(data))
        return HandlingResult.success()


class SetQuickCommand(ExecuteCommand, JsonCommandMqttP2P):
    """Apply a native scenario change."""

    NAME = "setQuickCommand"

    def __init__(self, data: QuickCommandEdit) -> None:
        super().__init__(dict(data))

    @classmethod
    def _create_from_mqtt(cls, data: dict[str, Any]) -> SetQuickCommand:
        return cls(cast("QuickCommandEdit", data))

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        if self.handle(event_bus, response).state == HandlingState.SUCCESS:
            event_bus.request_refresh(QuickCommandEvent)


@dataclass(frozen=True)
class QuickCommandDefinition:
    """Native scenario definition supplied by the caller."""

    name: str
    icon: str
    targets: list[QuickCleanTarget]

    @classmethod
    def from_rooms(
        cls, name: str, rooms: list[RoomCleaningParameters]
    ) -> QuickCommandDefinition:
        """Build a supported T90S room scenario with native editor defaults."""
        if not 2 <= len(name) <= 99 or not name.isprintable() or name != name.strip():
            raise ValueError("Invalid scenario name")
        if not rooms or len({room.room_id for room in rooms}) != len(rooms):
            raise ValueError("Empty or duplicate rooms")
        return cls(
            name, "map-customize-selectarea", [room.to_target() for room in rooms]
        )


class SaveQuickCommand(SetQuickCommand):
    """Create or edit a scenario with its complete native definition."""

    def __init__(
        self,
        map_id: str,
        definition: QuickCommandDefinition,
        qcid: str = "",
        from_ai_recommend: bool = False,
    ) -> None:
        data: QuickCommandEdit = {
            "act": "mod" if qcid else "add",
            "mid": map_id,
            "qcid": qcid,
            "type": 1,
            "name": definition.name,
            "icon": definition.icon,
            "content": ";".join(target.encode() for target in definition.targets),
            "sched": [],
        }
        if from_ai_recommend:
            data["fromAiRecommend"] = 1
        super().__init__(data)


class DeleteQuickCommand(SetQuickCommand):
    """Delete one scenario, or a native batch of scenarios."""

    def __init__(self, map_id: str, qcid: str) -> None:
        super().__init__({"act": "del", "mid": map_id, "qcid": qcid})


class SortQuickCommands(SetQuickCommand):
    """Save the scenario order for a map."""

    def __init__(self, map_id: str, ids: list[str]) -> None:
        super().__init__({"act": "mod", "mid": map_id, "sort": ",".join(ids)})


class CleanQuickCommand(ExecuteCommand):
    """Start an explicitly identified native scenario."""

    NAME = "clean_V2"

    def __init__(self, qcid: str) -> None:
        super().__init__(
            {"act": "start", "content": {"type": "qcClean", "value": qcid}}
        )
