"""Scenario tests."""

from __future__ import annotations

from typing import Any

import pytest

from deebot_client.commands.json.scenario import CleanScenario, GetScenarios
from deebot_client.events import Scenario, ScenariosEvent
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_execute_command


def _get_entry(*scenarios: dict[str, Any]) -> dict[str, Any]:
    return {
        "array": list(scenarios),
        "mid": "123456789",
        "sort": "",
        "supportBatchDel": 1,
    }


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        (
            [
                _get_entry(
                    {
                        "content": "3,0,-1960:6042:-3191:2898,2,1,30,1,1",
                        "fromAiRecommend": 0,
                        "icon": "map-customize-pet",
                        "mid": "123456789",
                        "name": "Litter box",
                        "qcid": "5863",
                        "state": 0,
                        "type": 1,
                    },
                    {
                        "content": "1,0,,1,1,30,1,1",
                        "fromAiRecommend": 0,
                        "icon": "map-customize-sweepdrag",
                        "mid": "123456789",
                        "name": "Hallway",
                        "qcid": "5129",
                        "state": 0,
                        "type": 1,
                    },
                )
            ],
            [Scenario("5863", "Litter box"), Scenario("5129", "Hallway")],
        ),
        ([_get_entry()], []),
    ],
    ids=["scenarios", "no_scenarios"],
)
async def test_GetScenarios(
    data: list[dict[str, Any]], expected: list[Scenario]
) -> None:
    """Test GetScenarios."""
    json, firmware_event = get_request_json(get_success_body(data))
    await assert_command(
        GetScenarios(), json, (firmware_event, ScenariosEvent(expected))
    )


async def test_CleanScenario() -> None:
    """Test CleanScenario."""
    await assert_execute_command(
        CleanScenario("5863"),
        {"act": "start", "content": {"type": "qcClean", "value": "5863"}},
    )
