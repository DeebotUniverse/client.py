"""Voice assistant state command module."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import VoiceAssistantStateEvent
from deebot_client.message import HandlingResult

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus

from .common import GetEnableCommand, SetEnableCommand


class GetVoiceAssistantState(GetEnableCommand):
    """Get voice assistant state command."""

    NAME = "getVoiceAssistantState"
    EVENT_TYPE = VoiceAssistantStateEvent

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(
            VoiceAssistantStateEvent(
                bool(data["enable"]),
                data.get("lifeRemind"),
                data.get("wakeupWord"),
            )
        )
        return HandlingResult.success()

    @classmethod
    def handle_set_args(
        cls, event_bus: EventBus, args: dict[str, Any]
    ) -> HandlingResult:
        """Apply acknowledged fields without dropping other known settings."""
        previous = event_bus.get_last_event(VoiceAssistantStateEvent)
        if isinstance(previous, VoiceAssistantStateEvent):
            args = {
                "lifeRemind": previous.life_remind,
                "wakeupWord": previous.wakeup_word,
                **args,
            }
        return cls._handle_body_data_dict(event_bus, args)


class SetVoiceAssistantState(SetEnableCommand):
    """Set voice assistant state command."""

    NAME = "setVoiceAssistantState"
    get_command = GetVoiceAssistantState

    def __init__(
        self,
        enable: bool,
        life_remind: int | None = None,
        wakeup_word: int | None = None,
    ) -> None:
        super().__init__(enable)
        if isinstance(self._args, dict):
            if life_remind is not None:
                self._args["lifeRemind"] = life_remind
            if wakeup_word is not None:
                self._args["wakeupWord"] = wakeup_word

    @classmethod
    def _create_from_mqtt(cls, data: dict[str, Any]) -> SetVoiceAssistantState:
        return SetVoiceAssistantState(
            bool(data["enable"]), data.get("lifeRemind"), data.get("wakeupWord")
        )


class SetVoiceLifeReminder(SetVoiceAssistantState):
    """Set the consumable voice reminder with its native enable field."""

    def __init__(self, enable: bool) -> None:
        super().__init__(True, life_remind=int(enable))


class SetVoiceWakeupWord(SetVoiceAssistantState):
    """Select a wakeup word using the current native voice settings."""

    def __init__(self, current: VoiceAssistantStateEvent, word: int) -> None:
        if word not in (0, 2):
            msg = "Unsupported wakeup word for the T90S"
            raise ValueError(msg)
        super().__init__(current.enabled, current.life_remind, word)
