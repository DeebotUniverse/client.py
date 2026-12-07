"""Cached map info commands."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, NotRequired, TypedDict, cast

from deebot_client.commands.json.common import (
    ExecuteCommand,
    JsonCommandMqttP2P,
    JsonCommandWithMessageHandling,
)
from deebot_client.events import (
    CachedMapInfoEvent,
    MapSetType,
    MultimapStateEvent,
)
from deebot_client.events.map import CachedMapDetailsEvent
from deebot_client.logging_filter import get_logger
from deebot_client.message import HandlingResult, HandlingState
from deebot_client.messages.json.map.cached_map_info import OnCachedMapInfo

if TYPE_CHECKING:
    from deebot_client.authentication import Authenticator
    from deebot_client.event_bus import EventBus
    from deebot_client.models import ApiDeviceInfo

_LOGGER = get_logger(__name__)


class GetCachedMapInfo(JsonCommandWithMessageHandling, OnCachedMapInfo):
    """Get cached map info command."""

    NAME = "getCachedMapInfo"

    def _handle_response(
        self, event_bus: EventBus, response: dict[str, Any]
    ) -> HandlingResult:
        """Handle response from a command.

        :return: A message response
        """
        result = super()._handle_response(event_bus, response)
        if (
            result.state == HandlingState.SUCCESS
            and result.args
            and (map_obj := event_bus.capabilities.map)
        ):
            map_id = result.args["map_id"]
            result.requested_commands.extend(
                [map_obj.set.execute(map_id, entry) for entry in MapSetType]
            )

            if map_obj.info:
                result.requested_commands.append(map_obj.info.execute(map_id))

        return result


class CachedMapEdit(TypedDict):
    """Native cached map operation."""

    act: str
    mid: NotRequired[str]
    enable: NotRequired[int]
    name: NotRequired[str]
    angle: NotRequired[int]
    reMid: NotRequired[str]
    msgid: NotRequired[str]
    userUsing: NotRequired[int]
    userSetting: NotRequired[dict[str, int]]


class SetCachedMapInfo(ExecuteCommand, JsonCommandMqttP2P):
    """Execute a native cached map operation."""

    NAME = "setCachedMapInfo"

    def __init__(self, data: CachedMapEdit) -> None:
        super().__init__(dict(data))

    @classmethod
    def _create_from_mqtt(cls, data: dict[str, Any]) -> SetCachedMapInfo:
        return cls(cast("CachedMapEdit", data))

    def _handle_mqtt_p2p(self, event_bus: EventBus, response: dict[str, Any]) -> None:
        if self.handle(event_bus, response).state == HandlingState.SUCCESS:
            capability = event_bus.capabilities.map
            if (
                capability is not None
                and capability.cached_details is not None
                and capability.multi_state is not None
                and isinstance(self._args, dict)
                and self._args.get("act") == "userchangemap"
                and "enable" in self._args
                and event_bus.has_subscribers(MultimapStateEvent)
            ):
                event_bus.request_refresh(MultimapStateEvent)
            else:
                event_bus.request_refresh(CachedMapInfoEvent)


class SetCachedMultiMapState(SetCachedMapInfo):
    """Change the native multi-map mode, with an explicit retained map if needed."""

    def __init__(self, enable: bool, keep_map_id: str | None = None) -> None:
        if keep_map_id is not None and (
            enable or not keep_map_id or keep_map_id == "0"
        ):
            msg = "A retained map is only valid when disabling multi-map mode"
            raise ValueError(msg)
        data: CachedMapEdit = {"act": "userchangemap", "enable": int(enable)}
        if keep_map_id is not None:
            data["mid"] = keep_map_id
        super().__init__(data)

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        if isinstance(self._args, dict) and self._args["enable"] == 0:
            # H5 requires a retained map when several saved maps are affected.
            # Read the current inventory instead of trusting an old snapshot.
            current = await GetCachedMapInfo().execute(
                authenticator, device_info, event_bus
            )
            details = event_bus.get_last_event(CachedMapDetailsEvent)
            if not current.device_reached or details is None:
                _LOGGER.warning(
                    "Read cached map information before disabling multi-map mode"
                )
                return HandlingResult(HandlingState.FAILED), current.raw_response
            eligible = {
                row["mid"]
                for row in details.info
                if row.get("built") == 1
                and row.get("index") != 3
                and row.get("userOprated") not in (0, 3, "0", "3")
                and row.get("mid") not in (None, "", "0")
            }
            keep = self._args.get("mid")
            if (keep is None and len(eligible) > 1) or (
                keep is not None and keep not in eligible
            ):
                _LOGGER.warning(
                    "Choose a saved map explicitly before disabling multi-map mode"
                )
                return HandlingResult(HandlingState.FAILED), {}
        result, response = await super()._execute(authenticator, device_info, event_bus)
        if result.state == HandlingState.SUCCESS:
            result.requested_commands.append(GetCachedMapInfo())
        return result, response


class RenameMap(SetCachedMapInfo):
    """Rename a cached map."""

    def __init__(self, map_id: str, name: str) -> None:
        super().__init__({"act": "mod", "mid": map_id, "name": name})


class RotateMap(SetCachedMapInfo):
    """Set the map orientation in degrees."""

    def __init__(self, map_id: str, angle: int) -> None:
        super().__init__({"act": "rotate", "mid": map_id, "angle": angle})


class SelectMap(SetCachedMapInfo):
    """Select the user's map with the native userUsing contract."""

    def __init__(self, map_id: str) -> None:
        super().__init__({"act": "userchangemap", "mid": map_id, "userUsing": 1})


class BackupMap(SetCachedMapInfo):
    """Create the map backup."""

    def __init__(self, map_id: str) -> None:
        super().__init__({"act": "backup", "mid": map_id})


class RestoreMap(SetCachedMapInfo):
    """Restore a map from its explicit backup identifier."""

    def __init__(self, map_id: str, backup_id: str) -> None:
        super().__init__({"act": "restore", "mid": map_id, "reMid": backup_id})


class ReplaceMap(SetCachedMapInfo):
    """Replace a map with the explicitly selected map."""

    def __init__(self, map_id: str, replacement_id: str, message_id: str) -> None:
        super().__init__(
            {
                "act": "replace",
                "mid": map_id,
                "reMid": replacement_id,
                "msgid": message_id,
            }
        )


class SaveMap(SetCachedMapInfo):
    """Save a newly built map."""

    def __init__(self, map_id: str, user_setting: dict[str, int] | None = None) -> None:
        data: CachedMapEdit = {"act": "save", "mid": map_id}
        if user_setting is not None:
            data["userSetting"] = user_setting
        super().__init__(data)


class DeleteMap(SetCachedMapInfo):
    """Delete the explicitly identified cached map."""

    def __init__(self, map_id: str) -> None:
        super().__init__({"act": "del", "mid": map_id})


class ResolveMapExpansion(SetCachedMapInfo):
    """Accept or discard the newly discovered map extension."""

    def __init__(self, map_id: str, original_id: str, accept: bool) -> None:
        super().__init__(
            {
                "act": "replace" if accept else "del",
                "mid": map_id,
                "reMid": original_id,
            }
        )
