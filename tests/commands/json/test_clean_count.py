from __future__ import annotations

import pytest

from deebot_client.commands.json import GetCleanCount, SetCleanCount
from deebot_client.commands.json.clean_count import SetCleanCountOnceOrTwice
from deebot_client.events import CleanCountEvent
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_set_command


async def test_GetCleanCount() -> None:
    json, firmware_event = get_request_json(get_success_body({"count": 2}))
    await assert_command(GetCleanCount(), json, (firmware_event, CleanCountEvent(2)))


@pytest.mark.parametrize("count", [1, 2, 3])
async def test_SetCleanCount(count: int) -> None:
    args = {"count": count}
    await assert_set_command(SetCleanCount(count), args, CleanCountEvent(count))


@pytest.mark.parametrize("count", [0, 3, 4, True, 1.0])
def test_invalid_native_count(count: int) -> None:
    with pytest.raises(ValueError, match="Expected one or two passes"):
        SetCleanCountOnceOrTwice(count)
