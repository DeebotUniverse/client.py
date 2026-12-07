"""Native voice packages."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from deebot_client.command import InitParam
from deebot_client.events import VoicePackageEvent
from deebot_client.message import HandlingState
from deebot_client.messages.json.voice import OnVoiceV2

from .common import ExecuteCommand, JsonCommandMqttP2P, JsonGetCommand

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetVoiceV2(JsonGetCommand, OnVoiceV2):
    """Read the current voice package and download status."""

    NAME = "getVoice_V2"


class SetVoiceV2(ExecuteCommand, JsonCommandMqttP2P):
    """Request a voice package change using a native language and voice identifier."""

    NAME = "setVoice_V2"
    _mqtt_params = MappingProxyType(
        {
            "enable": InitParam(bool),
            "type": InitParam(str, "language"),
            "vid": InitParam(str, "voice_id"),
        }
    )

    def __init__(self, enable: bool, language: str, voice_id: str) -> None:
        super().__init__({"enable": int(enable), "type": language, "vid": voice_id})

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        if self.handle(event_bus, response).state == HandlingState.SUCCESS:
            event_bus.request_refresh(VoicePackageEvent)
