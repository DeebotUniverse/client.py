"""Native video settings, not the video session transport."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.events import AudioCallEvent, LiveLaunchPwdStateEvent
from deebot_client.message import HandlingResult, HandlingState

from .common import ExecuteCommand, JsonCommandMqttP2P, JsonGetCommand

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetAudioCallState(JsonGetCommand):
    """Read native audio call state."""

    NAME = "getAudioCallState"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(AudioCallEvent(data["state"], data.get("clientId")))
        return HandlingResult.success()


class SetAudioCallState(ExecuteCommand, JsonCommandMqttP2P):
    """Set audio call state for an existing authorized video session."""

    NAME = "setAudioCallState"
    _mqtt_params = MappingProxyType(
        {"state": InitParam(bool, "enable"), "clientId": InitParam(str, "client_id")}
    )

    def __init__(self, enable: bool, client_id: str) -> None:
        super().__init__({"state": int(enable), "clientId": client_id})

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        if self.handle(event_bus, response).state == HandlingState.SUCCESS:
            event_bus.request_refresh(AudioCallEvent)


class GetLiveLaunchPwdState(JsonGetCommand):
    """Read video access state without exposing any password material."""

    NAME = "getLiveLaunchPwdState"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        previous = event_bus.get_last_event(LiveLaunchPwdStateEvent)
        event_bus.notify(
            LiveLaunchPwdStateEvent(
                data.get("enable", previous.enable if previous else None),
                data.get("state", previous.state if previous else None),
                data.get("hasPwd", previous.has_pwd if previous else None),
            )
        )
        return HandlingResult.success()
