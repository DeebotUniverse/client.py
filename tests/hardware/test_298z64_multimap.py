"""Native multi-map mode and explicit retained-map choice."""

from __future__ import annotations

from unittest.mock import AsyncMock, Mock

import pytest

from deebot_client.authentication import Authenticator
from deebot_client.commands.json.map.cached_map_info import (
    GetCachedMapInfo,
    SetCachedMapInfo,
    SetCachedMultiMapState,
)
from deebot_client.event_bus import EventBus
from deebot_client.events import CachedMapInfoEvent, MultimapStateEvent
from deebot_client.events.map import CachedMapDetailsEvent
from deebot_client.hardware import get_static_device_info
from deebot_client.message import HandlingState
from deebot_client.messages.json.map.cached_map_info import OnCachedMapInfo
from deebot_client.models import ApiDeviceInfo, Credentials
from tests.helpers import get_request_json, get_success_body


@pytest.mark.parametrize("device_class", ["twunby", "kr0277", "298z64"])
@pytest.mark.parametrize("enable", [0, 1, None, 2])
@pytest.mark.parametrize("has_saved_map", [False, True])
async def test_cached_mode_projection(
    device_class: str, enable: int | None, has_saved_map: bool
) -> None:
    info = await get_static_device_info(device_class)
    assert info is not None
    bus = EventBus(AsyncMock(), info.capabilities)
    maps = [{"mid": "a", "built": 1, "using": 0, "angle": 0}] if has_saved_map else []
    result = OnCachedMapInfo.handle(
        bus, {"body": {"data": {"info": maps, "enable": enable}}}
    )
    if device_class == "298z64" and enable in (0, 1):
        assert result.state == HandlingState.SUCCESS
        assert bus.get_last_event(MultimapStateEvent) == MultimapStateEvent(
            bool(enable)
        )
    else:
        assert result.state == HandlingState.ANALYSE_LOGGED
        assert bus.get_last_event(MultimapStateEvent) is None
    await bus.teardown()


def saved_map(mid: str, index: int, user_operated: int = 1) -> dict[str, int | str]:
    return {
        "mid": mid,
        "index": index,
        "built": 1,
        "using": 0,
        "userOprated": user_operated,
    }


@pytest.mark.parametrize(
    ("enable", "keep", "maps", "allowed"),
    [
        (True, None, None, True),
        (False, None, None, False),
        (False, None, [], True),
        (False, None, [saved_map("a", 0)], True),
        (
            False,
            None,
            [saved_map("a", 0), saved_map("tmp", 3), saved_map("discarded", 1, 3)],
            True,
        ),
        (False, None, [saved_map("a", 0), saved_map("b", 1)], False),
        (False, "b", [saved_map("a", 0), saved_map("b", 1)], True),
        (False, "missing", [saved_map("a", 0)], False),
    ],
)
async def test_multimap_write(
    enable: bool,
    keep: str | None,
    maps: list[dict[str, int | str]] | None,
    allowed: bool,
) -> None:
    info = await get_static_device_info("298z64")
    assert info is not None
    capability = info.capabilities.map
    assert capability is not None
    assert capability.multi_state is not None
    assert capability.multi_state.get == [GetCachedMapInfo()]
    assert capability.disable_multi_state is not None
    bus = EventBus(AsyncMock(), info.capabilities)
    # Deliberately stale one-map inventory: the fresh reply must determine the choice.
    bus.notify(CachedMapDetailsEvent([saved_map("old", 0)], 1))
    bus.notify(MultimapStateEvent(True))
    auth = Mock(spec_set=Authenticator)
    auth.authenticate = AsyncMock(return_value=Credentials("token", "user", 9999))
    responses = []
    if not enable:
        responses.append(
            get_request_json(
                get_success_body(
                    {"info": maps or [], "enable": 1 if maps is not None else 2}
                )
            )[0]
        )
    if allowed:
        responses.extend(
            [
                get_request_json(get_success_body({}))[0],
                get_request_json(get_success_body({"info": [], "enable": int(enable)}))[
                    0
                ],
            ]
        )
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
    command = (
        capability.multi_state.set(enable)
        if keep is None
        else capability.disable_multi_state.execute(keep)
    )
    result = await command.execute(auth, device, bus)
    assert result.device_reached is allowed
    calls = [call.args[1] for call in auth.post_authenticated.call_args_list]
    prefix = [] if enable else ["getCachedMapInfo"]
    if allowed:
        assert [call["cmdName"] for call in calls] == [
            *prefix,
            "setCachedMapInfo",
            "getCachedMapInfo",
        ]
        expected = {"act": "userchangemap", "enable": int(enable)}
        if keep is not None:
            expected["mid"] = keep
        assert calls[len(prefix)]["payload"]["body"]["data"] == expected
        assert bus.get_last_event(MultimapStateEvent) == MultimapStateEvent(enable)
    else:
        assert [call["cmdName"] for call in calls] == prefix
    await bus.teardown()


@pytest.mark.parametrize("subscriber", [True, False])
async def test_multimap_mqtt_refresh(subscriber: bool) -> None:
    info = await get_static_device_info("298z64")
    assert info is not None
    bus = Mock(spec_set=EventBus)
    bus.capabilities = info.capabilities
    bus.has_subscribers.return_value = subscriber
    command = SetCachedMapInfo.create_from_mqtt(
        b'{"body":{"data":{"act":"userchangemap","enable":1}}}'
    )
    command.handle_mqtt_p2p(bus, b'{"body":{"code":0,"msg":"ok"}}')
    bus.request_refresh.assert_called_once_with(
        MultimapStateEvent if subscriber else CachedMapInfoEvent
    )
    bus.notify.assert_not_called()


@pytest.mark.parametrize(("enable", "keep"), [(True, "a"), (False, "0"), (False, "")])
def test_invalid_retained_map(enable: bool, keep: str) -> None:
    with pytest.raises(ValueError, match="retained map"):
        SetCachedMultiMapState(enable, keep)
