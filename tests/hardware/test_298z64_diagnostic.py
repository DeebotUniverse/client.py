"""Keep service commands explicit and outside the normal robot capabilities."""

from __future__ import annotations

from dataclasses import fields

import pytest

from deebot_client.capabilities import CapabilityExecute
from deebot_client.commands.json.diagnostic import (
    DebugHeartbeat,
    GetDebugMsg,
    GetModuleDetail,
    SetFct,
    StartModuleCheck,
)
from deebot_client.events import DebugMessageEvent, ModuleDetailEvent
from deebot_client.hardware import get_static_device_info


@pytest.mark.parametrize("device_class", ["twunby", "kr0277", "298z64"])
async def test_diagnostic_scope(device_class: str) -> None:
    info = await get_static_device_info(device_class)
    assert info is not None
    caps = info.capabilities
    assert caps.get_refresh_commands(ModuleDetailEvent) == []
    assert caps.get_refresh_commands(DebugMessageEvent) == []
    technical = {
        "module_detail",
        "debug_message",
        "service_mode",
        "diagnostic_heartbeat",
        "module_check",
    }
    assert technical.isdisjoint(field.name for field in fields(caps))
    if device_class != "298z64":
        assert caps.diagnostic is None
        return
    diagnostic = caps.diagnostic
    assert diagnostic is not None
    assert {field.name for field in fields(diagnostic)} == technical
    for field in fields(diagnostic):
        assert isinstance(getattr(diagnostic, field.name), CapabilityExecute)
    assert diagnostic.module_detail is not None
    assert diagnostic.module_detail.execute("r_his") == GetModuleDetail("r_his")
    assert diagnostic.debug_message is not None
    assert diagnostic.debug_message.execute() == GetDebugMsg()
    assert diagnostic.service_mode is not None
    assert diagnostic.service_mode.execute(True) == SetFct(True)
    assert diagnostic.service_mode.execute(False) == SetFct(False)
    assert diagnostic.diagnostic_heartbeat is not None
    assert diagnostic.diagnostic_heartbeat.execute("r_time") == DebugHeartbeat("r_time")
    assert diagnostic.module_check is not None
    assert diagnostic.module_check.execute(
        "r", "deebot_running_check"
    ) == StartModuleCheck("r", "deebot_running_check")
