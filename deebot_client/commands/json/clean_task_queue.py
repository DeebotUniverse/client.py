"""Read the native cleaning task queue."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, NotRequired, TypedDict, cast

from deebot_client.events import CleanTaskQueueEvent
from deebot_client.message import HandlingState
from deebot_client.messages.json.clean_task_queue import OnCleanTaskQueue

from .common import ExecuteCommand, JsonCommandMqttP2P, JsonGetCommand

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetCleanTaskQueue(JsonGetCommand, OnCleanTaskQueue):
    """Get the ordered native task queue."""

    NAME = "getCleanTaskQueue"


class CleanTaskOperation(TypedDict):
    """Native task update operation."""

    operation_type: str
    task_id: int
    insert_position: NotRequired[int]
    content: NotRequired[list[dict[str, Any]] | dict[str, Any]]


class CleanTaskAction(ExecuteCommand, JsonCommandMqttP2P):
    """Execute a native task queue mutation."""

    NAME = "cleanTaskAction"

    def __init__(self, operation: CleanTaskOperation) -> None:
        super().__init__({"params": [{"intent": "update", "agent": [operation]}]})

    @classmethod
    def _create_from_mqtt(cls, data: dict[str, Any]) -> CleanTaskAction:
        return cls(cast("CleanTaskOperation", data["params"][0]["agent"][0]))

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        if self.handle(event_bus, response).state == HandlingState.SUCCESS:
            event_bus.request_refresh(CleanTaskQueueEvent)


class InsertCleanTasks(CleanTaskAction):
    """Insert complete native tasks relative to an existing task."""

    def __init__(
        self, task_id: int, position: int, tasks: list[dict[str, Any]]
    ) -> None:
        super().__init__(
            {
                "operation_type": "insert",
                "task_id": task_id,
                "insert_position": position,
                "content": tasks,
            }
        )


class DeleteCleanTask(CleanTaskAction):
    """Delete an identified task from the native queue."""

    def __init__(self, task_id: int) -> None:
        super().__init__({"operation_type": "delete", "task_id": task_id})


class AdjustCleanTask(CleanTaskAction):
    """Replace cleaning parameters while preserving the original native task."""

    def __init__(self, task: dict[str, Any], clean_parameters: dict[str, int]) -> None:
        content = {
            **task,
            "parameter": {**task["parameter"], "clean_para": clean_parameters},
        }
        super().__init__(
            {
                "operation_type": "adjust_parameter",
                "task_id": task["task_id"],
                "content": content,
            }
        )
