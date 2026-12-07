"""Read the native AI map."""

from __future__ import annotations

from deebot_client.commands.json.common import JsonGetCommand
from deebot_client.messages.json.map.ai_map import OnAIMapV2


class GetAIMapV2(JsonGetCommand, OnAIMapV2):
    """Read the AI map, including carpet tassel records."""

    NAME = "getAIMap_V2"
