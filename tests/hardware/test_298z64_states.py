"""Verify native states without changing the existing models' contracts."""

from __future__ import annotations

import pytest

from deebot_client.commands.json.charge_state import GetChargeState
from deebot_client.commands.json.work_state import GetWorkState
from deebot_client.events import Event, StateEvent
from deebot_client.events.station import (
    ChargeStateEvent,
    State as StationState,
    StationEvent,
    WorkStateEvent,
)
from deebot_client.message import HandlingResult, HandlingState
from deebot_client.models import State
from tests.commands.json import assert_command
from tests.helpers import get_request_json, get_success_body


@pytest.mark.parametrize("device_class", ["kr0277", "298z64"])
@pytest.mark.parametrize("charging", [0, 1, 2])
async def test_charge_projection(device_class: str, charging: int) -> None:
    data = {"isCharging": charging, "mode": "slot"}
    response, firmware = get_request_json(get_success_body(data))
    events: list[Event] = [firmware]
    if device_class == "298z64":
        events.append(ChargeStateEvent(charging, mode="slot"))
    if charging == 1 or (charging == 2 and device_class == "298z64"):
        events.append(StateEvent(State.DOCKED))
    await assert_command(GetChargeState(), response, events, device_class=device_class)


@pytest.mark.parametrize("device_class", ["kr0277", "298z64"])
@pytest.mark.parametrize(
    ("robot", "station", "native_status"),
    [
        ("idle", "goWashing", State.RETURNING),
        ("cleaning", "spinDrying", State.DOCKED),
        ("mapping", "idle", State.CLEANING),
    ],
)
async def test_extended_work_state(
    device_class: str, robot: str, station: str, native_status: State
) -> None:
    data = {"robotState": {"state": robot}, "stationState": {"state": station}}
    response, firmware = get_request_json(get_success_body(data))
    if device_class == "298z64":
        phase = (
            StationState.WASHING_MOP if station == "spinDrying" else StationState.IDLE
        )
        await assert_command(
            GetWorkState(),
            response,
            (
                firmware,
                WorkStateEvent(data),
                StateEvent(native_status),
                StationEvent(phase),
            ),
            device_class=device_class,
        )
    else:
        await assert_command(
            GetWorkState(),
            response,
            firmware,
            device_class=device_class,
            handling_result=HandlingResult(HandlingState.ANALYSE_LOGGED),
        )
