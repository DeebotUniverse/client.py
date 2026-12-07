"""Native diagnostic commands and responses."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from deebot_client.commands.json.diagnostic import (
    DebugHeartbeat,
    GetDebugMsg,
    GetModuleDetail,
    SetFct,
    StartModuleCheck,
)
from deebot_client.events import DebugMessageEvent, ModuleDetailEvent
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_execute_command

if TYPE_CHECKING:
    from deebot_client.commands.json.common import ExecuteCommand


@pytest.mark.parametrize(
    ("command", "args"),
    [
        (SetFct(True), {"enable": 1}),
        (SetFct(False), {"enable": 0}),
        (DebugHeartbeat("r_time"), {"type": "r_time"}),
        (DebugHeartbeat("c_time"), {"type": "c_time"}),
        (
            StartModuleCheck("r", "r_check"),
            {"act": "start", "model": "r", "bid": "r_check"},
        ),
    ],
)
async def test_diagnostic_action(command: ExecuteCommand, args: dict[str, Any]) -> None:
    await assert_execute_command(command, args)


@pytest.mark.parametrize("module", ["r_his", "r_check", "r_debug", "c_debug"])
async def test_module_detail(module: str) -> None:
    data = {"type": module, "content": '{"test":0}', "detail": '{"test":1}'}
    command = GetModuleDetail(module)
    assert command._args == {"type": module}
    response, firmware = get_request_json(get_success_body(data))
    await assert_command(
        command, response, (firmware, ModuleDetailEvent(data)), device_class="298z64"
    )


async def test_debug_message() -> None:
    response, firmware = get_request_json(get_success_body({"value": "diagnostic"}))
    await assert_command(
        GetDebugMsg(),
        response,
        (firmware, DebugMessageEvent("diagnostic")),
        device_class="298z64",
    )
