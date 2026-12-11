"""Named switch settings."""

from __future__ import annotations

from enum import StrEnum
from typing import TYPE_CHECKING, Any

from deebot_client.events import CarpetAutoFanBoostEvent, ContinuousCleaningEvent
from deebot_client.events.switch_state import SwitchStateEvent
from deebot_client.message import HandlingResult, HandlingState

from .auto_add_cleaner import GetAutoAddCleaner
from .common import JsonGetCommand, JsonSetCommand

if TYPE_CHECKING:
    from deebot_client.authentication import Authenticator
    from deebot_client.event_bus import EventBus
    from deebot_client.models import ApiDeviceInfo


class SwitchFunction(StrEnum):
    """Known named switch functions."""

    CONTINUOUS_CLEANING = "BreakPoint"
    CARPET_AUTO_FAN_BOOST = "CarpetPressure"
    CARPET_STRATEGY = "carpetDefaultSetting"
    CARPET_FIRST = "carpetCleaningFirst"
    CARPET_FINE = "carpetCleaningFine"
    CARPET_TASSEL = "carpetTassel"
    FLOOR_DIRECTION = "floorDirectionClean"
    AUTO_MOP = "autoMop"
    STAIN_DETECTION = "aistain"
    PET_PRESENCE = "homePet"
    PET_SNAP = "petSnap"
    PET_OBSTRUCTION = "petObstruction"
    ENTRUST_CLEAN = "entrustClean"
    AGENT_CLEAN = "agentClean"
    DUST_BOX_DRYING = "dustBoxDrying"
    DETERGENT_CONCENTRATION = "disinfectantConcentration"
    YIKO_SPEAK_MODE = "yikoSpeakMode"
    YIKO_ROBO_GPT = "yikoRoboGPT"
    ULTRASONIC_RECOGNITION = "ultrasonicRecognizeLevel"


class GetSwitchState(JsonGetCommand):
    """Read named switches and project the existing standard events."""

    NAME = "getSwitchState"

    def __init__(self, functions: tuple[SwitchFunction, ...]) -> None:
        super().__init__({"funcs": [function.value for function in functions]})

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        previous = event_bus.get_last_event(SwitchStateEvent)
        values = dict(previous.values) if isinstance(previous, SwitchStateEvent) else {}
        values.update(data)
        event_bus.notify(SwitchStateEvent(values))
        if data.get("BreakPoint") in (0, 1):
            event_bus.notify(ContinuousCleaningEvent(bool(data["BreakPoint"])))
        if data.get("CarpetPressure") in (0, 1):
            event_bus.notify(CarpetAutoFanBoostEvent(bool(data["CarpetPressure"])))
        return HandlingResult.success()


class SetSwitchState(JsonSetCommand):
    """Set one named switch without rewriting unrelated settings."""

    NAME = "setSwitchState"
    get_command = GetSwitchState

    def __init__(self, function: SwitchFunction, value: int) -> None:
        allowed = (0, 1, 2, 3) if function == SwitchFunction.CARPET_STRATEGY else (0, 1)
        if value not in allowed:
            msg = "Invalid switch value"
            raise ValueError(msg)
        super().__init__({function.value: int(value)})

    @classmethod
    def _create_from_mqtt(cls, data: dict[str, Any]) -> SetSwitchState:
        if len(data) != 1:
            msg = "Expected a single named switch"
            raise ValueError(msg)
        key, value = next(iter(data.items()))
        return cls(SwitchFunction(key), value)


class SetDetergentConcentration(SetSwitchState):
    """Change concentration only when automatic dosing is explicitly enabled."""

    def __init__(self, value: int) -> None:
        super().__init__(SwitchFunction.DETERGENT_CONCENTRATION, value)

    async def _execute(
        self,
        authenticator: Authenticator,
        device_info: ApiDeviceInfo,
        event_bus: EventBus,
    ) -> tuple[HandlingResult, dict[str, Any]]:
        current = await GetAutoAddCleaner().execute(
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
            or type(data.get("enable")) is not int
            or data["enable"] != 1
        ):
            return HandlingResult(HandlingState.FAILED), current.raw_response
        return await super()._execute(authenticator, device_info, event_bus)

    @classmethod
    def _create_from_mqtt(cls, data: dict[str, Any]) -> SetDetergentConcentration:
        return cls(data[SwitchFunction.DETERGENT_CONCENTRATION.value])
