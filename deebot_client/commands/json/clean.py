"""Clean commands."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import CleanInfoEvent, StateEvent
from deebot_client.logging_filter import get_logger
from deebot_client.message import HandlingResult, HandlingState, MessageBodyDataDict
from deebot_client.models import ApiDeviceInfo, CleanAction, CleanMode, State

from .clean_count import GetCleanCount
from .common import ExecuteCommand, JsonCommandWithMessageHandling

if TYPE_CHECKING:
    from deebot_client.authentication import Authenticator
    from deebot_client.event_bus import EventBus

_LOGGER = get_logger(__name__)


class Clean(ExecuteCommand):
    """Clean command."""

    NAME = "clean"

    def __init__(self, action: CleanAction) -> None:
        super().__init__(self._get_args(action))

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        """Execute command."""
        state = event_bus.get_last_event(StateEvent)
        if state and isinstance(self._args, dict):
            if (
                self._args["act"] == CleanAction.RESUME.value
                and state.state != State.PAUSED
            ):
                self._args = self._get_args(CleanAction.START)
            elif (
                self._args["act"] == CleanAction.START.value
                and state.state == State.PAUSED
            ):
                self._args = self._get_args(CleanAction.RESUME)

        return await super()._execute(authenticator, device_info, event_bus)

    def _get_args(self, action: CleanAction) -> dict[str, Any]:
        args = {"act": action.value}
        if action == CleanAction.START:
            args["type"] = CleanMode.AUTO.value
        return args


class CleanArea(Clean):
    """Clean area command."""

    def __init__(
        self, mode: CleanMode, area: list[int | float], cleanings: int = 1
    ) -> None:
        self._additional_args = {
            "type": mode.value,
            "content": ",".join(str(i) for i in area),
            "count": cleanings,
        }
        super().__init__(CleanAction.START)

    def _get_args(self, action: CleanAction) -> dict[str, Any]:
        args = super()._get_args(action)
        if action == CleanAction.START:
            args.update(self._additional_args)
        return args


class CleanV2(Clean):
    """Clean V2 command."""

    NAME = "clean_V2"

    def _get_args(self, action: CleanAction) -> dict[str, Any]:
        content: dict[str, str] = {}
        args = {"act": action.value, "content": content}
        match action:
            case CleanAction.START:
                content["type"] = CleanMode.AUTO.value
            case CleanAction.STOP | CleanAction.PAUSE:
                content["type"] = ""
        return args


class CleanAreaV2(CleanV2):
    """Clean area command."""

    def __init__(
        self, mode: CleanMode, area: list[int | float], cleanings: int = 1
    ) -> None:
        value = ",".join(str(i) for i in area)
        if mode == CleanMode.FREE_CLEAN:
            value = f"{cleanings},{value}"
        self._additional_content = {
            "type": mode.value,
            "value": value,
        }
        super().__init__(CleanAction.START)

    def _get_args(self, action: CleanAction) -> dict[str, Any]:
        args = super()._get_args(action)
        if action == CleanAction.START:
            args["content"].update(self._additional_content)
        return args


class CleanV2ActOnly(CleanV2):
    """Clean V2 variant with content only on start."""

    def _get_args(self, action: CleanAction) -> dict[str, Any]:
        args = super()._get_args(action)
        if action != CleanAction.START:
            args.pop("content", None)
        return args


class CleanAreaFreeV2(CleanV2ActOnly):
    """Encode freeClean selections using the configured global pass count.

    An omitted count uses the current robot setting. An explicit count must
    match that setting; changing it is a separate SetCleanCount operation.
    """

    def __init__(
        self, mode: CleanMode, area: list[int | float], cleanings: int | None = None
    ) -> None:
        if mode == CleanMode.SPOT_AREA:
            if not area or any(int(room) != room or room < 0 for room in area):
                msg = "Expected room identifiers"
                raise ValueError(msg)
            value = ";".join(f"1,{int(room)}" for room in area)
        elif mode == CleanMode.CUSTOM_AREA:
            if not area or len(area) % 4 or any(int(point) != point for point in area):
                msg = "Expected groups of four integer coordinates"
                raise ValueError(msg)
            records = []
            for index in range(0, len(area), 4):
                x1, y1, x2, y2 = area[index : index + 4]
                if x1 == x2 or y1 == y2:
                    msg = "Empty rectangle"
                    raise ValueError(msg)
                records.append(
                    f"3,null,{int(max(x1, x2))},{int(max(y1, y2))},"
                    f"{int(min(x1, x2))},{int(min(y1, y2))}"
                )
            value = ";".join(records)
        else:
            msg = "Clean mode not supported by this command"
            raise ValueError(msg)
        if cleanings is not None and (
            type(cleanings) is not int or cleanings not in (1, 2)
        ):
            msg = "Expected one or two passes"
            raise ValueError(msg)
        self._selection = value
        self._cleanings = cleanings
        super().__init__(CleanAction.START)

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        state = event_bus.get_last_event(StateEvent)
        if self._cleanings is not None and (
            state is None or state.state != State.PAUSED
        ):
            current = await GetCleanCount().execute(
                authenticator, device_info, event_bus
            )
            data = (
                current.raw_response.get("resp", current.raw_response)
                .get("body", {})
                .get("data", {})
            )
            if (
                not current.device_reached
                or not isinstance(data, dict)
                or type(data.get("count")) is not int
                or data["count"] != self._cleanings
            ):
                _LOGGER.warning(
                    "freeClean requires the configured pass count to match %s; use SetCleanCount explicitly",
                    self._cleanings,
                )
                return HandlingResult(HandlingState.FAILED), current.raw_response
        return await super()._execute(authenticator, device_info, event_bus)

    def _get_args(self, action: CleanAction) -> dict[str, Any]:
        args = super()._get_args(action)
        if action == CleanAction.START:
            args["content"] = {
                "type": CleanMode.FREE_CLEAN.value,
                "value": self._selection,
            }
        return args


class GetCleanInfo(JsonCommandWithMessageHandling, MessageBodyDataDict):
    """Get clean info command."""

    NAME = "getCleanInfo"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        if event_bus.capabilities.clean.info:
            event_bus.notify(CleanInfoEvent(data))
            # The native work-state command is authoritative for this profile.
            return HandlingResult.success()

        status: State | None = None
        state = data.get("state")
        if data.get("trigger") == "alert":
            status = State.ERROR
        elif state in ("clean", "washing"):
            clean_state = data.get("cleanState", {})
            motion_state = clean_state.get("motionState")
            if motion_state == "working":
                status = State.CLEANING
            elif motion_state == "pause":
                status = State.PAUSED
            elif motion_state == "goCharging":
                status = State.RETURNING

            clean_type = clean_state.get("type")
            content = clean_state.get("content", {})
            if "type" in content:
                clean_type = content.get("type")

            if clean_type == "customArea":
                area_values = content
                if "value" in content:
                    area_values = content.get("value")

                _LOGGER.debug("Last custom area values (x1,y1,x2,y2): %s", area_values)

        elif state == "goCharging":
            status = State.RETURNING
        elif state == "idle":
            status = State.IDLE

        if status:
            event_bus.notify(StateEvent(status))
            return HandlingResult.success()

        return HandlingResult.analyse()


class GetCleanInfoV2(GetCleanInfo):
    """Get clean info v2 command."""

    NAME = "getCleanInfo_V2"
