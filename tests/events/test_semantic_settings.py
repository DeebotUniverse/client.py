"""Test native setting projections."""

from __future__ import annotations

import pytest

from deebot_client.events import AICleanItemsEvent, FillLightEvent, WorkProgressEvent
from deebot_client.events.mop_auto_wash_frequency import (
    WashFrequencyMode,
    WashInfoEvent,
    WashMode,
)
from deebot_client.events.switch_state import CarpetStrategy, SwitchStateEvent


@pytest.mark.parametrize(
    ("key", "property_name"),
    [
        ("carpetCleaningFirst", "carpet_first"),
        ("carpetCleaningFine", "carpet_fine"),
        ("carpetTassel", "carpet_tassel"),
        ("floorDirectionClean", "floor_direction"),
        ("dustBoxDrying", "dust_box_drying"),
        ("homePet", "pet_presence"),
        ("aistain", "stain_detection"),
    ],
)
@pytest.mark.parametrize(
    ("value", "expected"),
    [(0, False), (1, True), (2, None), ("1", None), (True, None), (None, None)],
)
def test_binary_projection(
    key: str, property_name: str, value: object, expected: bool | None
) -> None:
    assert getattr(SwitchStateEvent({key: value}), property_name) is expected
    assert getattr(SwitchStateEvent({}), property_name) is None


@pytest.mark.parametrize("strategy", list(CarpetStrategy))
def test_carpet_strategy(strategy: CarpetStrategy) -> None:
    assert (
        SwitchStateEvent({"carpetDefaultSetting": strategy.value}).carpet_strategy
        is strategy
    )


@pytest.mark.parametrize("mode", list(WashMode))
def test_wash_mode(mode: WashMode) -> None:
    assert WashInfoEvent({"mode": mode.value}).mode is mode


@pytest.mark.parametrize("mode", list(WashFrequencyMode))
def test_wash_frequency_mode(mode: WashFrequencyMode) -> None:
    assert WashInfoEvent({"wiseMode": mode.value}).frequency_mode is mode


@pytest.mark.parametrize("value", [None, "1", True, -1, 4])
def test_invalid_enum_projections(value: object) -> None:
    assert SwitchStateEvent({"carpetDefaultSetting": value}).carpet_strategy is None
    assert WashInfoEvent({"mode": value}).mode is None
    assert WashInfoEvent({"wiseMode": value}).frequency_mode is None


@pytest.mark.parametrize(
    ("value", "expected"),
    [(0, False), (1, True), (2, None), (True, None), (None, None)],
)
def test_intelligence_projections(value: int | None, expected: bool | None) -> None:
    assert FillLightEvent({"workMode": value, "videoMode": 1}).work_light is expected
    assert (
        AICleanItemsEvent({1: value} if value is not None else {}).particulate_cleaning
        is expected
    )


@pytest.mark.parametrize(
    ("value", "expected"), [(None, None), (-1, 0), (50, 50), (100, 100), (101, 100)]
)
def test_progress_projection(value: int | None, expected: int | None) -> None:
    event = WorkProgressEvent(value, value, 999)
    assert event.cleaning_percentage == expected
    assert event.washing_percentage == expected
    assert event.clean == value
    assert event.dry == 999
