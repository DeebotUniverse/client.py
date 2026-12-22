from __future__ import annotations

from typing import TYPE_CHECKING, Any
from unittest.mock import AsyncMock, Mock, patch

import pytest

from deebot_client.command import Command
from deebot_client.commands.json.charge_state import GetChargeState
from deebot_client.commands.json.work_state import GetWorkState
from deebot_client.events import StateEvent
from deebot_client.hardware.s7xubq import get_device_info
from deebot_client.models import CleanAction, CleanMode, State

if TYPE_CHECKING:
    from deebot_client.capabilities import CapabilityCleanAction


@pytest.fixture
def clean_action() -> CapabilityCleanAction:
    return get_device_info().capabilities.clean.action


def test_state_commands() -> None:
    capabilities = get_device_info().capabilities

    assert capabilities.state.get == [GetChargeState(), GetWorkState()]
    assert capabilities.station is not None
    assert capabilities.station.state.get == [GetWorkState()]


@pytest.mark.parametrize(
    "action", [CleanAction.START, CleanAction.PAUSE, CleanAction.RESUME]
)
def test_clean_uses_rop_envelope(
    clean_action: CapabilityCleanAction, action: CleanAction
) -> None:
    command = clean_action.command(action)

    with patch("deebot_client.hardware.s7xubq.time.time", return_value=1700000000.5):
        payload = command._get_payload()

    assert command.NAME == "clean_V2"
    assert payload == {
        "header": {
            "ver": 0.1,
            "priority": 1,
            "ts": 1700000000500,
            "channel": "ROP",
        },
        "body": {
            "data": {
                "act": action.value,
                "content": {"type": "auto"},
                "noVoiceResp": 0,
            }
        },
    }


def test_stop_uses_default_envelope(clean_action: CapabilityCleanAction) -> None:
    command = clean_action.command(CleanAction.STOP)

    payload = command._get_payload()

    assert command.NAME == "clean_V2"
    assert isinstance(payload, dict)
    assert "channel" not in payload["header"]
    assert payload["body"] == {"data": {"act": "stop"}}


@pytest.mark.parametrize(
    ("mode", "area", "content"),
    [
        (CleanMode.SPOT_AREA, [0], {"type": "freeClean", "value": "1,0"}),
        (CleanMode.SPOT_AREA, [3, 0], {"type": "freeClean", "value": "1,3;1,0"}),
        (CleanMode.SPOT_AREA, [5.0], {"type": "freeClean", "value": "1,5"}),
        (
            CleanMode.CUSTOM_AREA,
            [1, 2, 3, 4],
            {"type": "customArea", "value": "1,2,3,4"},
        ),
    ],
)
def test_clean_area(
    clean_action: CapabilityCleanAction,
    mode: CleanMode,
    area: list[int | float],
    content: dict[str, str],
) -> None:
    assert clean_action.area is not None

    command = clean_action.area(mode, area, 2)
    payload = command._get_payload()

    assert command.NAME == "clean_V2"
    assert isinstance(payload, dict)
    assert payload["header"]["channel"] == "ROP"
    assert payload["body"] == {
        "data": {"act": "start", "content": content, "noVoiceResp": 0}
    }


async def test_clean_while_paused(clean_action: CapabilityCleanAction) -> None:
    """A full clean is resumed, a room clean is always started with its rooms."""
    assert clean_action.area is not None
    event_bus = Mock()
    event_bus.get_last_event.return_value = StateEvent(State.PAUSED)
    sent: list[Any] = []

    async def _execute(self: Command, *_: Any) -> tuple[Any, dict[str, Any]]:
        sent.append(self._args)
        return Mock(), {}

    with patch.object(Command, "_execute", _execute):
        for command in (
            clean_action.command(CleanAction.START),
            clean_action.area(CleanMode.SPOT_AREA, [5], 1),
        ):
            await command._execute(AsyncMock(), Mock(), event_bus)

    assert sent == [
        {"act": "resume", "content": {"type": "auto"}, "noVoiceResp": 0},
        {
            "act": "start",
            "content": {"type": "freeClean", "value": "1,5"},
            "noVoiceResp": 0,
        },
    ]
