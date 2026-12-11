"""Verify the native freeClean sequence without an implicit settings write."""

from __future__ import annotations

from unittest.mock import AsyncMock, Mock

import pytest

from deebot_client.authentication import Authenticator
from deebot_client.commands.xml.clean import CleanArea
from deebot_client.event_bus import EventBus
from deebot_client.events import CleanCountEvent, StateEvent
from deebot_client.hardware import get_static_device_info
from deebot_client.models import ApiDeviceInfo, CleanMode, Credentials, State
from tests.helpers import get_request_json, get_success_body


@pytest.mark.parametrize(
    ("requested", "current", "paused", "expected_names", "success"),
    [
        (None, 2, False, ["clean_V2"], True),
        (1, 1, False, ["getCleanCount", "clean_V2"], True),
        (2, 2, False, ["getCleanCount", "clean_V2"], True),
        (1, 2, False, ["getCleanCount"], False),
        (2, 1, False, ["getCleanCount"], False),
        (2, None, False, ["getCleanCount"], False),
        (2, True, False, ["getCleanCount"], False),
        (2, 1, True, ["clean_V2"], True),
    ],
)
@pytest.mark.parametrize("wrapped", [True, False])
async def test_free_clean_count(
    requested: int | None,
    current: int | None,
    paused: bool,
    expected_names: list[str],
    success: bool,
    wrapped: bool,
) -> None:
    info = await get_static_device_info("298z64")
    assert info is not None
    bus = EventBus(AsyncMock(), info.capabilities)
    bus.notify(CleanCountEvent(2))  # deliberately stale cached setting
    if paused:
        bus.notify(StateEvent(State.PAUSED))
    auth = Mock(spec_set=Authenticator)
    auth.authenticate = AsyncMock(return_value=Credentials("token", "user", 9999))
    data = [] if requested is None or paused else [{"count": current}]
    if success:
        data.append({})
    responses = [get_request_json(get_success_body(item))[0] for item in data]
    if not wrapped:
        responses = [{"ret": item["ret"], **item["resp"]} for item in responses]
    auth.post_authenticated = AsyncMock(side_effect=responses)
    device = ApiDeviceInfo(
        {
            "company": "company",
            "did": "did",
            "name": "name",
            "nick": "nick",
            "resource": "resource",
            "class": "298z64",
        }
    )
    action = info.capabilities.clean.action
    assert action.area_uses_global_count
    assert action.area is not None
    command = (
        action.area(CleanMode.SPOT_AREA, [9, 10])
        if requested is None
        else action.area(CleanMode.SPOT_AREA, [9, 10], requested)
    )
    result = await command.execute(auth, device, bus)
    calls = [call.args[1] for call in auth.post_authenticated.call_args_list]
    assert [call["cmdName"] for call in calls] == expected_names
    assert result.device_reached is success
    if success:
        expected = (
            {"act": "resume"}
            if paused
            else {"act": "start", "content": {"type": "freeClean", "value": "1,9;1,10"}}
        )
        assert calls[-1]["payload"]["body"]["data"] == expected
    await bus.teardown()


@pytest.mark.parametrize("device_class", ["twunby", "qhe2o2"])
async def test_other_area_defaults_unchanged(device_class: str) -> None:
    info = await get_static_device_info(device_class)
    assert info is not None
    action = info.capabilities.clean.action
    assert not action.area_uses_global_count
    assert action.area is not None
    assert action.area(CleanMode.SPOT_AREA, [9]) == action.area(
        CleanMode.SPOT_AREA, [9], 1
    )


def test_xml_area_default_unchanged() -> None:
    assert CleanArea(CleanMode.SPOT_AREA, [9]) == CleanArea(CleanMode.SPOT_AREA, [9], 1)
