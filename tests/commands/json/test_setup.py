"""Native Matter, onboarding and demonstration contracts."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from deebot_client.commands.json.beginner_guide import SetBeginnerOnlineGuide
from deebot_client.commands.json.display import (
    ClearDisplayStats,
    Display,
    GetDisplayStats,
)
from deebot_client.commands.json.matter import (
    ClearMatterFabrics,
    GetChipAgentList,
    GetChipAgentNet,
    RemoveMatterFabric,
    SetChipAgentList,
    SetChipAgentNet,
)
from deebot_client.events import (
    DisplayStatsEvent,
    MatterFabricEvent,
    MatterPairingEvent,
)
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_execute_command

if TYPE_CHECKING:
    from deebot_client.command import Command
    from deebot_client.commands.json.common import ExecuteCommand
    from deebot_client.commands.json.display import DisplayParameters
    from deebot_client.events import Event


@pytest.mark.parametrize(
    "fabrics", [[], [{"id": 7, "label": "test", "bindTime": 1796500000}]]
)
async def test_matter_fabrics(fabrics: list[dict[str, Any]]) -> None:
    response, firmware = get_request_json(get_success_body(fabrics))
    response["resp"]["body"]["data"] = fabrics
    await assert_command(
        GetChipAgentList(),
        response,
        (firmware, MatterFabricEvent(fabrics)),
        device_class="298z64",
    )


@pytest.mark.parametrize(
    ("command", "args"),
    [
        (RemoveMatterFabric(7), {"act": "del", "id": 7}),
        (ClearMatterFabrics(), {"act": "clear"}),
        (SetChipAgentNet(True), {"act": "start"}),
        (SetChipAgentNet(False), {"act": "stop"}),
        (ClearDisplayStats(), {"type": "clear"}),
        (
            SetBeginnerOnlineGuide(
                {
                    "act": "begin",
                    "cn": 0,
                    "lang": "fr_fr",
                    "country": "FR",
                    "step": "welcome",
                    "stepList": ["welcome", "voice", "end"],
                }
            ),
            {
                "act": "begin",
                "cn": 0,
                "lang": "fr_fr",
                "country": "FR",
                "step": "welcome",
                "stepList": ["welcome", "voice", "end"],
            },
        ),
        (
            SetBeginnerOnlineGuide(
                {"act": "holdAndStopAudio", "cn": 0, "lang": "fr_fr", "country": "FR"}
            ),
            {"act": "holdAndStopAudio", "cn": 0, "lang": "fr_fr", "country": "FR"},
        ),
        (
            SetBeginnerOnlineGuide(
                {"act": "quit", "cn": 0, "lang": "fr_fr", "country": "FR"}
            ),
            {"act": "quit", "cn": 0, "lang": "fr_fr", "country": "FR"},
        ),
    ],
)
async def test_setup_action(command: ExecuteCommand, args: dict[str, Any]) -> None:
    await assert_execute_command(command, args)


@pytest.mark.parametrize(
    ("command", "data", "event"),
    [
        (
            GetChipAgentNet(),
            {
                "startRsp": 0,
                "totalTime": 900,
                "leftTime": 899,
                "qrcode": "synthetic-code",
                "pairingCode": "synthetic-pin",
            },
            MatterPairingEvent(0, 900, 899),
        ),
        (GetChipAgentNet(), {"startRsp": 2}, MatterPairingEvent(2, None, None)),
        (
            GetDisplayStats(),
            {"totalArea": 15, "totalTime": 10},
            DisplayStatsEvent({"totalArea": 15, "totalTime": 10}),
        ),
    ],
)
async def test_setup_read(command: Command, data: dict[str, Any], event: Event) -> None:
    response, firmware = get_request_json(get_success_body(data))
    await assert_command(command, response, (firmware, event), device_class="298z64")


def test_matter_mqtt() -> None:
    assert SetChipAgentList.create_from_mqtt(
        b'{"body":{"data":{"act":"del","id":7}}}'
    ) == RemoveMatterFabric(7)
    assert (
        SetChipAgentList.create_from_mqtt(b'{"body":{"data":{"act":"clear"}}}')
        == ClearMatterFabrics()
    )
    with pytest.raises(ValueError, match="Unknown Matter fabric operation"):
        SetChipAgentList.create_from_mqtt(b'{"body":{"data":{"act":"del"}}}')


@pytest.mark.parametrize(
    "data",
    [
        {"type": 1001},
        {"type": 2001},
        {"type": 1000},
        {"type": 1002},
        {"type": 18},
        {"type": 20},
        {"type": 24},
        {"type": 19, "water": 51},
        {"type": 25},
        {
            "type": 26,
            "param1": 255,
            "param2": 51,
            "param3": 1,
            "param4": 0,
            "param5": 255,
        },
        {"type": 27, "param1": 1, "param2": 2},
        {"type": 28, "param1": 0, "param2": 3, "param3": 255},
        {"type": 29, "param1": 3, "water": 20},
        {"type": 32},
        {"type": 34},
        {"type": 9, "mode": 1, "water": 1, "speed": 2},
        {"type": 9, "moveSpeed": 250},
        {"type": 30},
        {"type": 35, "moveSpeed": 500},
        {"type": 36, "moveSpeed": 100},
    ],
)
async def test_display_native_parameters(data: DisplayParameters) -> None:
    await assert_execute_command(Display(data), dict(data))
