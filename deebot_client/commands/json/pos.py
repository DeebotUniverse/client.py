"""Position command module."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import CachedMapInfoEvent, Position, PositionsEvent
from deebot_client.events.map import MopPositionEvent
from deebot_client.message import HandlingResult, HandlingState, MessageBodyDataDict
from deebot_client.rs.map import PositionType

from .common import JsonCommandWithMessageHandling, JsonGetCommand

if TYPE_CHECKING:
    from deebot_client.authentication import Authenticator
    from deebot_client.event_bus import EventBus
    from deebot_client.models import ApiDeviceInfo


class GetPos(JsonCommandWithMessageHandling, MessageBodyDataDict):
    """Get position command."""

    NAME = "getPos"

    def __init__(self) -> None:
        super().__init__(["chargePos", "deebotPos"])

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        positions = []

        for type_str in ["deebotPos", "chargePos"]:
            data_positions = data.get(type_str, [])

            if isinstance(data_positions, dict):
                data_positions = [data_positions]

            positions.extend(
                [
                    Position(
                        type=PositionType.from_str(type_str),
                        x=entry["x"],
                        y=entry["y"],
                        a=entry.get("a", 0),
                    )
                    for entry in data_positions
                    if entry.get("invalid", 0) == 0
                ]
            )

        if positions:
            event_bus.notify(PositionsEvent(positions=positions))
            return HandlingResult.success()

        return HandlingResult.analyse()


class GetPosV2(GetPos):
    """Read position for the active map."""

    NAME = "getPos_V2"

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        cached = event_bus.get_last_event(CachedMapInfoEvent)
        active = [entry.id for entry in cached.maps if entry.using] if cached else []
        if len(active) != 1:
            return HandlingResult(HandlingState.FAILED), {}
        self._args = {"type": ["chargePos", "deebotPos"], "mid": active[0]}
        return await super()._execute(authenticator, device_info, event_bus)


class GetMopPos(JsonGetCommand):
    """Read the native mop outline."""

    NAME = "getMopPos"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        event_bus.notify(MopPositionEvent(data["mid"], data["value"]))
        return HandlingResult.success()
