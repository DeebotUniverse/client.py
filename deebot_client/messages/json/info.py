"""Native bundled response and fragment notification."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar
from weakref import WeakKeyDictionary

import orjson

from deebot_client.message import HandlingResult, HandlingState, MessageBodyDataDict

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


def handle_info_bundle(event_bus: EventBus, data: dict[str, Any]) -> HandlingResult:
    """Dispatch successful sub-responses through the existing message handlers."""
    from deebot_client.messages.json import MESSAGES, get_legacy_message  # noqa: PLC0415

    handled = False
    for name, response in data.items():
        if not name.startswith("get") or name == "getInfo":
            continue
        if not isinstance(response, dict) or response.get("code") != 0:
            continue
        message_name = "on" + name[3:]
        decoder = MESSAGES.get(message_name)
        if decoder is None:
            decoder = get_legacy_message(
                message_name,
                message_name.removesuffix("_V2"),
                has_map=event_bus.capabilities.map is not None,
            )
        if decoder is not None:
            result = decoder.handle(event_bus, {"body": {"data": response.get("data")}})
            handled |= result.state == HandlingState.SUCCESS
    return HandlingResult.success() if handled else HandlingResult.analyse()


class OnInfo(MessageBodyDataDict):
    """Assemble native onInfo fragments for each device."""

    NAME = "onInfo"
    _pending: ClassVar[WeakKeyDictionary[EventBus, tuple[int, dict[int, str]]]] = (
        WeakKeyDictionary()
    )

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        value = data.get("d_val")
        try:
            total = int(str(data["d_sum"]))
            index = int(str(data["d_seq"]))
        except KeyError, ValueError:
            return HandlingResult.analyse()
        if not isinstance(value, str) or total < 1 or not 0 <= index <= total:
            return HandlingResult.analyse()
        count, fragments = cls._pending.get(event_bus, (total, {}))
        if count != total or (index in fragments and fragments[index] != value):
            fragments = {}
        fragments[index] = value
        if len(fragments) < total:
            cls._pending[event_bus] = (total, fragments)
            return HandlingResult.success()
        cls._pending.pop(event_bus, None)
        indices = sorted(fragments)
        if indices not in (list(range(total)), list(range(1, total + 1))):
            return HandlingResult.analyse()
        try:
            message = orjson.loads("".join(fragments[i] for i in indices))
            bundle = message["body"]["data"]
            if isinstance(bundle, str):
                bundle = orjson.loads(bundle)
        except KeyError, TypeError, orjson.JSONDecodeError:
            return HandlingResult.analyse()
        return (
            handle_info_bundle(event_bus, bundle)
            if isinstance(bundle, dict)
            else HandlingResult.analyse()
        )
