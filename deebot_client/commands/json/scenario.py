"""Scenario commands."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import Scenario, ScenariosEvent
from deebot_client.message import HandlingResult, MessageBodyDataList
from deebot_client.models import CleanAction

from .clean import CleanV2
from .common import JsonCommandWithMessageHandling

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetScenarios(JsonCommandWithMessageHandling, MessageBodyDataList):
    """Get scenarios command."""

    NAME = "getQuickCommand"

    def __init__(self) -> None:
        super().__init__({"type": "1,2"})

    @classmethod
    def _handle_body_data_list(
        cls, event_bus: EventBus, data: list[dict[str, Any]]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        event_bus.notify(
            ScenariosEvent(
                [
                    Scenario(id=str(scenario["qcid"]), name=scenario["name"])
                    for entry in data
                    for scenario in entry["array"]
                ]
            )
        )
        return HandlingResult.success()


class CleanScenario(CleanV2):
    """Clean scenario command."""

    def __init__(self, scenario_id: str) -> None:
        self._scenario_id = scenario_id
        super().__init__(CleanAction.START)

    def _get_args(self, action: CleanAction) -> dict[str, Any]:
        args = super()._get_args(action)
        if action == CleanAction.START:
            args["content"] = {"type": "qcClean", "value": self._scenario_id}
        return args
