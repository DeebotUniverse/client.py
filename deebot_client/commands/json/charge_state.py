"""Charge state commands."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import StateEvent
from deebot_client.events.station import ChargeStateEvent, WorkStateEvent
from deebot_client.message import HandlingResult, MessageBodyDataDict
from deebot_client.models import State

from .common import JsonCommandWithMessageHandling
from .const import CODE

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class GetChargeState(JsonCommandWithMessageHandling, MessageBodyDataDict):
    """Get charge state command."""

    NAME = "getChargeState"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        charging = data.get("isCharging")
        station = event_bus.capabilities.station
        extended = station is not None and station.charge_state is not None
        if extended and type(charging) is int and charging in (0, 1, 2):
            event_bus.notify(
                ChargeStateEvent(charging, data.get("chargeRate"), data.get("mode"))
            )
        if charging == 1 or (extended and charging == 2):
            event_bus.notify(StateEvent(State.DOCKED))
        elif (
            extended
            and station is not None
            and station.work_state is not None
            and type(charging) is int
            and charging == 0
            and event_bus.get_last_event(StateEvent) == StateEvent(State.DOCKED)
            and (work := event_bus.get_last_event(WorkStateEvent)) is not None
            and work.robot.get("state") == "cleaning"
            and work.station.get("state") == "idle"
        ):
            # A charging notification can follow the start of cleaning while
            # the robot is leaving the dock. Reconcile once it reports away.
            event_bus.notify(
                StateEvent(State.PAUSED if work.paused else State.CLEANING)
            )
        return HandlingResult.success()

    @classmethod
    def _handle_body(cls, event_bus: EventBus, body: dict[str, Any]) -> HandlingResult:
        if body.get(CODE, 0) == 0:
            # Call this also if code is not in the body
            return super()._handle_body(event_bus, body)

        status: State | None = None
        if body.get("msg") == "fail":
            if body["code"] == "30007":  # Already charging
                status = State.DOCKED
            elif body["code"] in ("3", "5"):
                # 3 -> Bot in stuck state, example dust bin out
                # 5 -> Busy with another command
                status = State.ERROR

        if status:
            event_bus.notify(StateEvent(status))
            return HandlingResult.success()

        return HandlingResult.analyse()
