"""Native one-occurrence suspension."""

from __future__ import annotations

import pytest

from deebot_client.commands.json.schedule import SetScheduleEnabled, SkipScheduleOnce
from deebot_client.hardware import get_static_device_info
from tests.commands.json import assert_execute_command


@pytest.mark.parametrize("device_class", ["twunby", "298z64"])
async def test_skip_once_capability(device_class: str) -> None:
    info = await get_static_device_info(device_class)
    assert info is not None
    caps = info.capabilities.clean
    assert caps is not None
    if device_class != "298z64":
        assert caps.skip_schedule_once is None
        return
    assert caps.skip_schedule_once is not None
    schedule = {
        "sid": "5744",
        "enable": 1,
        "hour": 9,
        "minute": 0,
        "repeat": "1010100",
        "content": {
            "name": "clean",
            "jsonStr": '{"router":"plan","content":{"type":"qcClean","value":"5948"}}',
        },
        "mid": "42",
        "state": 0,
        "supportBatchDel": 1,
    }
    skip = caps.skip_schedule_once.execute(schedule)
    assert isinstance(skip, SkipScheduleOnce)
    await assert_execute_command(
        skip,
        {**schedule, "act": "mod", "enable": 2},
    )
    assert schedule["enable"] == 1
    await assert_execute_command(
        SetScheduleEnabled(schedule, False), {**schedule, "act": "mod", "enable": 0}
    )
    await assert_execute_command(
        SetScheduleEnabled(schedule, True), {**schedule, "act": "mod", "enable": 1}
    )
