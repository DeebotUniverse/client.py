"""Base work state messages."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import StateEvent
from deebot_client.events.station import (
    ChargeStateEvent,
    State as StationState,
    StationEvent,
    WorkStateEvent,
)
from deebot_client.message import HandlingResult, MessageBodyDataDict
from deebot_client.models import State as RobotState

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus

_WORK_STATE_2_EVENTS: dict[
    str, dict[str, tuple[RobotState | None, StationState | None]]
] = {
    "idle": {
        "idle": (None, StationState.IDLE),
        "goCharging": (RobotState.RETURNING, StationState.IDLE),
        "goEmptying": (RobotState.RETURNING, StationState.IDLE),
        "emptying": (RobotState.DOCKED, StationState.EMPTYING_DUSTBIN),
        "washing": (RobotState.DOCKED, StationState.WASHING_MOP),
        "drying": (RobotState.DOCKED, StationState.DRYING_MOP),
    },
    "cleaning": {
        "idle": (RobotState.CLEANING, StationState.IDLE),
        "goCharging": (RobotState.RETURNING, StationState.IDLE),
        "goEmptying": (RobotState.RETURNING, StationState.IDLE),
        "emptying": (RobotState.DOCKED, StationState.EMPTYING_DUSTBIN),
        "washing": (RobotState.DOCKED, StationState.WASHING_MOP),
        "drying": (RobotState.DOCKED, StationState.DRYING_MOP),
    },
}

# Native station phases for profiles declaring the extended work-state capability.
_NATIVE_STATION_STATES: dict[str, tuple[RobotState | None, StationState | None]] = {
    "goWashing": (RobotState.RETURNING, StationState.IDLE),
    "goDrying": (RobotState.RETURNING, StationState.IDLE),
    "goSelfCleaning": (RobotState.RETURNING, StationState.IDLE),
    "goSuperCharging": (RobotState.RETURNING, StationState.IDLE),
    "spinDrying": (RobotState.DOCKED, StationState.WASHING_MOP),
    "selfCleaning": (None, None),
    "deebotSelfClean": (None, None),
    "cooling": (None, None),
    "reCharging": (None, None),
}


class OnWorkState(MessageBodyDataDict):
    """On work state message."""

    NAME = "onWorkState"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        robot = data.get("robotState", {})
        station = data.get("stationState", {})
        robot_state = robot.get("state")
        station_state = station.get("state")

        robot_status, station_status = _WORK_STATE_2_EVENTS.get(robot_state, {}).get(
            station_state, (None, None)
        )

        station_capability = event_bus.capabilities.station
        extended = (
            station_capability is not None and station_capability.work_state is not None
        )
        native_only = False
        if extended:
            if (
                robot_state in _WORK_STATE_2_EVENTS
                and station_state in _NATIVE_STATION_STATES
            ):
                robot_status, station_status = _NATIVE_STATION_STATES[station_state]
            elif robot_state == "mapping" and station_state == "idle":
                robot_status, station_status = RobotState.CLEANING, StationState.IDLE
            elif robot_state == station_state == "idle":
                charge = event_bus.get_last_event(ChargeStateEvent)
                previous = event_bus.get_last_event(StateEvent)
                if (
                    charge is not None
                    and charge.is_charging == 0
                    and previous is not None
                    and previous.state
                    in (
                        RobotState.CLEANING,
                        RobotState.PAUSED,
                        RobotState.RETURNING,
                    )
                ):
                    robot_status = RobotState.IDLE
            native_only = robot_state in (
                "idle",
                "cleaning",
                "mapping",
                "video",
                "moving",
            ) and (
                station_state in _WORK_STATE_2_EVENTS["idle"]
                or station_state in _NATIVE_STATION_STATES
            )
        if (robot_status, station_status) == (None, None) and not native_only:
            return HandlingResult.analyse()

        if extended:
            event_bus.notify(WorkStateEvent(data))

        if data.get("paused") == 1:
            robot_status = RobotState.PAUSED

        if robot_status is not None:
            event_bus.notify(StateEvent(robot_status))
        if station_status is not None:
            event_bus.notify(StationEvent(station_status))

        return HandlingResult.success()
