"""ClearMap commands."""

from __future__ import annotations

from .common import ExecuteCommand


class ClearMap(ExecuteCommand):
    """ClearMap state command."""

    NAME = "clearMap"

    def __init__(self) -> None:
        super().__init__({"type": "all"})


class ClearBuildingMap(ClearMap):
    """Clear the explicitly identified unfinished map."""

    def __init__(self, map_id: str) -> None:
        super().__init__()
        if isinstance(self._args, dict):
            self._args["mid"] = map_id
