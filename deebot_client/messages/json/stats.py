"""Stats messages."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from deebot_client.events import CleanJobStatus, ReportStatsEvent, StatsEvent
from deebot_client.message import HandlingResult, MessageBodyDataDict

if TYPE_CHECKING:
    from deebot_client.event_bus import EventBus


class ReportStats(MessageBodyDataDict):
    """Report stats message."""

    NAME = "reportStats"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        status = CleanJobStatus.CLEANING
        if "stop" not in data:
            status = CleanJobStatus.NO_STATUS
        elif data["stop"] != 0:
            status = CleanJobStatus(int(data["stopReason"]))

        stats_event = ReportStatsEvent(
            area=data.get("area"),
            time=data.get("time"),
            type=data.get("type"),
            cleaning_id=data["cid"],
            status=status,
            content=[int(float(x)) for x in data.get("content", "").split(",") if x],
        )
        event_bus.notify(stats_event)
        return HandlingResult.success()


class OnLastTimeStats(MessageBodyDataDict):
    """Last time stats message, sent by some newer models when a job is over."""

    NAME = "onLastTimeStats"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        Depending on the model, "stop", "stopReason", "cid" and "content" can be missing.

        :return: A message response
        """
        if data.get("stop") == 0:
            # Job still running
            return HandlingResult.success()

        if not (cleaning_id := data.get("cid") or data.get("start")):
            return HandlingResult.analyse()

        status = CleanJobStatus.FINISHED
        if (reason := data.get("stopReason")) is not None:
            status = CleanJobStatus(int(reason))

        event_bus.notify(
            ReportStatsEvent(
                area=data.get("area"),
                time=data.get("time"),
                type=data.get("type"),
                cleaning_id=str(cleaning_id),
                status=status,
                content=[
                    int(float(x)) for x in (data.get("content") or "").split(",") if x
                ],
            )
        )
        return HandlingResult.success()


class OnStats(MessageBodyDataDict):
    """Get stats command."""

    NAME = "onStats"

    @classmethod
    def _handle_body_data_dict(
        cls, event_bus: EventBus, data: dict[str, Any]
    ) -> HandlingResult:
        """Handle message->body->data and notify the correct event subscribers.

        :return: A message response
        """
        event_bus.notify(
            StatsEvent(area=data["area"], time=data["time"], type=data.get("type"))
        )
        return HandlingResult.success()
