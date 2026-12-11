"""Native map construction commands."""

from __future__ import annotations

from deebot_client.commands.json.common import ExecuteCommand


class QuickBuilding(ExecuteCommand):
    """Start a new quick map construction."""

    NAME = "clean_V2"

    def __init__(self) -> None:
        super().__init__(
            {"act": "start", "content": {"type": "quickBuilding"}, "router": "plan"}
        )


class ReBuilding(ExecuteCommand):
    """Rebuild the explicitly selected map."""

    NAME = "clean_V2"

    def __init__(self, map_id: str) -> None:
        if not map_id or map_id == "0":
            msg = "Expected an existing map identifier"
            raise ValueError(msg)
        super().__init__(
            {
                "act": "start",
                "content": {"type": "reBuilding", "value": map_id},
                "router": "plan",
            }
        )
