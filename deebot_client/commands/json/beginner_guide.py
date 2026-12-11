"""Native first-configuration guide commands."""

from __future__ import annotations

from typing import Any, NotRequired, TypedDict

from .common import ExecuteCommand


class BeginnerGuideStep(TypedDict):
    """Native guide request with the context supplied by the calling application."""

    act: str
    cn: int
    lang: str
    country: str
    step: NotRequired[str]
    stepList: NotRequired[list[str]]
    otaInfo: NotRequired[dict[str, Any]]


class SetBeginnerOnlineGuide(ExecuteCommand):
    """Send an explicit guide operation without starting an onboarding workflow."""

    NAME = "setBeginnerOnlineGuide"

    def __init__(self, data: BeginnerGuideStep) -> None:
        super().__init__(dict(data))
