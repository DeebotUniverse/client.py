from __future__ import annotations

import pytest

from deebot_client.commands.json import GetVoiceAssistantState, SetVoiceAssistantState
from deebot_client.commands.json.voice_assistant_state import (
    SetVoiceLifeReminder,
    SetVoiceWakeupWord,
)
from deebot_client.events import VoiceAssistantStateEvent
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_set_command, assert_set_enable_command


@pytest.mark.parametrize("value", [False, True])
async def test_GetVoiceAssistantState(*, value: bool) -> None:
    json, firmware_event = get_request_json(
        get_success_body({"enable": 1 if value else 0})
    )
    await assert_command(
        GetVoiceAssistantState(),
        json,
        (firmware_event, VoiceAssistantStateEvent(value)),
    )


@pytest.mark.parametrize("value", [False, True])
async def test_SetVoiceAssistantState(*, value: bool) -> None:
    await assert_set_enable_command(
        SetVoiceAssistantState(value), VoiceAssistantStateEvent, enabled=value
    )


async def test_voice_assistant_extended() -> None:
    response, firmware = get_request_json(
        get_success_body({"enable": 1, "lifeRemind": 1, "wakeupWord": 0})
    )
    await assert_command(
        GetVoiceAssistantState(),
        response,
        (firmware, VoiceAssistantStateEvent(True, 1, 0)),
        device_class="298z64",
    )


@pytest.mark.parametrize("enable", [True, False])
async def test_voice_life_reminder(enable: bool) -> None:
    await assert_set_command(
        SetVoiceLifeReminder(enable),
        {"enable": 1, "lifeRemind": int(enable)},
        VoiceAssistantStateEvent(True, int(enable)),
    )


@pytest.mark.parametrize("word", [0, 2])
async def test_voice_wakeup_word(word: int) -> None:
    await assert_set_command(
        SetVoiceWakeupWord(VoiceAssistantStateEvent(True, 1, 0), word),
        {"enable": 1, "lifeRemind": 1, "wakeupWord": word},
        VoiceAssistantStateEvent(True, 1, word),
    )
