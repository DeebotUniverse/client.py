"""Messages module."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from deebot_client.const import DataType
from deebot_client.logging_filter import get_logger
from deebot_client.message import Message

from .json import MESSAGES as JSON_MESSAGES, get_legacy_message
from .xml import MESSAGES as XML_MESSAGES

if TYPE_CHECKING:
    from deebot_client.models import StaticDeviceInfo

_LOGGER = get_logger(__name__)

MESSAGES = {
    DataType.JSON: JSON_MESSAGES,
    DataType.XML: XML_MESSAGES,
}


def get_message(
    message_name: str,
    static: StaticDeviceInfo,
) -> type[Message] | None:
    """Try to find the message for the given name.

    If there exists no exact match, some conversations are performed on the name to get message object similar to the name.
    """
    messages = MESSAGES.get(static.data_type)
    if messages is None:
        _LOGGER.warning("Datatype %s is not supported.", static.data_type)
        return None

    if message_type := messages.get(message_name, None):
        return message_type

    # V2 command responses/messages (e.g. getMapSet_V2, onCleanInfo_V2) must use
    # the V2 command handler instead of falling back to the V1/legacy command.
    normalized_name = re.sub(
        "^((on)|(off)|(report))",
        "get",
        message_name,
    )
    if normalized_name.endswith("_V2"):
        from deebot_client.commands.json import (  # noqa: PLC0415
            COMMANDS,
        )

        if (command := COMMANDS.get(normalized_name, None)) and issubclass(
            command, Message
        ):
            return command

    converted_name = message_name
    # T8 series and newer
    converted_name = converted_name.removesuffix("_V2")

    if message_type := messages.get(converted_name, None):
        return message_type

    if static.data_type == DataType.JSON and (
        found_message := get_legacy_message(
            message_name, converted_name, has_map=static.capabilities.map is not None
        )
    ):
        return found_message

    _LOGGER.debug('Unknown message "%s"', message_name)
    return None
