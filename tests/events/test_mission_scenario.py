"""Test native mission identity and fresh scenario projection."""

from __future__ import annotations

from typing import Any

import pytest

from deebot_client.commands.json.quick_command import QuickCommandDefinition
from deebot_client.events import (
    CleaningScenario,
    CleaningScenarioMap,
    QuickCommandEvent,
)
from deebot_client.events.quick_command import RoomCleaningParameters
from deebot_client.events.station import WorkStateEvent


@pytest.mark.parametrize(
    ("robot", "cleaning_id", "scenario_id"),
    [
        (
            {
                "state": "cleaning",
                "cleanState": {"cid": 91, "type": "qcClean", "qcCleanId": "17"},
            },
            "91",
            "17",
        ),
        (
            {
                "state": "cleaning",
                "cleanState": {"cid": "92", "type": "auto", "qcCleanId": "17"},
            },
            "92",
            None,
        ),
        (
            {
                "state": "idle",
                "cleanState": {"cid": 91, "type": "qcClean", "qcCleanId": "17"},
            },
            None,
            None,
        ),
        (
            {
                "state": "cleaning",
                "cleanState": {"cid": True, "type": "qcClean", "qcCleanId": False},
            },
            None,
            None,
        ),
        ({"state": "cleaning", "cleanState": None}, None, None),
    ],
)
def test_mission_identity(
    robot: dict[str, Any], cleaning_id: str | None, scenario_id: str | None
) -> None:
    event = WorkStateEvent({"robotState": robot, "stationState": {"state": "washing"}})
    assert event.cleaning_id == cleaning_id
    assert event.scenario_id == scenario_id


@pytest.mark.parametrize("wrapped", [True, False])
def test_scenario_inventory(wrapped: bool) -> None:
    maps = [
        {
            "mid": "42",
            "array": [
                {
                    "qcid": "17",
                    "type": 1,
                    "state": 0,
                    "name": "Cuisine",
                    "content": "1,6,,1,0,30,0,0,0",
                },
                {"qcid": "18", "type": 2, "state": 0, "name": "Other"},
            ],
        },
        {"mid": "43", "array": []},
    ]
    body = {"code": 0, "data": maps}
    response = (
        {"ret": "ok", "resp": {"body": body}}
        if wrapped
        else {"ret": "ok", "body": body}
    )
    assert QuickCommandEvent.from_response(response).scenario_maps == [
        CleaningScenarioMap(
            "42",
            [
                CleaningScenario("17", "Cuisine", True, "1,6,,1,0,30,0,0,0"),
                CleaningScenario("18", "Other", False, None),
            ],
        ),
        CleaningScenarioMap("43", []),
    ]


@pytest.mark.parametrize(
    "maps",
    [
        [{}],
        [{"mid": "1", "array": [{}]}],
        [{"mid": "1", "array": []}, {"mid": "1", "array": []}],
        [{"mid": "1", "array": [{"qcid": "17", "mid": "2", "type": 1, "name": "X"}]}],
        [
            {
                "mid": "1",
                "array": [
                    {"qcid": "17", "type": 1, "name": "X"},
                    {"qcid": "17", "type": 1, "name": "Y"},
                ],
            }
        ],
    ],
)
def test_invalid_inventory(maps: list[dict[str, Any]]) -> None:
    with pytest.raises(ValueError, match="Invalid scenario"):
        _ = QuickCommandEvent(maps).scenario_maps


@pytest.mark.parametrize(
    "response",
    [{}, {"ret": "ok", "body": {"code": 1, "data": []}}, {"ret": "ok", "resp": None}],
)
def test_failed_read(response: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match="Invalid scenario"):
        QuickCommandEvent.from_response(response)


def test_distinct_room_parameters_roundtrip() -> None:
    rooms = [
        RoomCleaningParameters(8, 2, "quiet", "vacuum", 29),
        RoomCleaningParameters(6, 1, "max", "mop_after_vacuum", 35),
    ]
    definition = QuickCommandDefinition.from_rooms("Evening", rooms)
    content = ";".join(target.encode() for target in definition.targets)
    assert content == "1,8,,2,1000,29,1,0,0;1,6,,1,1,35,3,0,0"
    assert CleaningScenario("17", "Evening", True, content).rooms == rooms
    assert (
        CleaningScenario("17", "Evening", True, content.replace(",0,0", ",1,0")).rooms
        is None
    )
