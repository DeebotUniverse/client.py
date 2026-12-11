"""Explicit native service diagnostic commands."""

from __future__ import annotations

from deebot_client.messages.json.diagnostic import OnDebugMsg, OnModuleDetail

from .common import ExecuteCommand, JsonGetCommand


class GetModuleDetail(JsonGetCommand, OnModuleDetail):
    """Read a module in an authorized diagnostic session."""

    NAME = "getModuleDetail"

    def __init__(self, module: str) -> None:
        super().__init__({"type": module})


class GetDebugMsg(JsonGetCommand, OnDebugMsg):
    """Read native debug text explicitly."""

    NAME = "getDebugMsg"


class SetFct(ExecuteCommand):
    """Enter or leave the native service mode explicitly."""

    NAME = "setFct"

    def __init__(self, enable: bool) -> None:
        super().__init__({"enable": int(enable)})


class DebugHeartbeat(ExecuteCommand):
    """Request native diagnostic data for the selected module."""

    NAME = "debugHeartbeat"

    def __init__(self, module: str) -> None:
        super().__init__({"type": module})


class StartModuleCheck(ExecuteCommand):
    """Explicitly request a native module check in service mode."""

    NAME = "check"

    def __init__(self, model: str, check_id: str) -> None:
        super().__init__({"act": "start", "model": model, "bid": check_id})
