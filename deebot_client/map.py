"""Map module."""

from __future__ import annotations

import asyncio
from base64 import b64encode
from compression import zstd
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, Final

import orjson

from deebot_client.events.map import CachedMapInfoEvent, MapChangedEvent, MapGridEvent

from .events import (
    MajorMapEvent,
    MapInfoEvent,
    MapSetEvent,
    MapSetType,
    MapSubsetEvent,
    MapTraceEvent,
    MinorMapEvent,
    Position,
    PositionsEvent,
    RoomsEvent,
)
from .exceptions import MapError
from .logging_filter import get_logger
from .models import Room
from .rs.map import MapData as MapDataRs, RotationAngle
from .rs.util import decompress_base64_data
from .util import (
    OnChangedDict,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from .capabilities import CapabilityMap
    from .device import DeviceCommandExecute
    from .event_bus import EventBus

_LOGGER = get_logger(__name__)


class Map:
    """Map representation."""

    def __init__(
        self,
        execute_command: DeviceCommandExecute,
        event_bus: EventBus,
        capabilities: CapabilityMap,
    ) -> None:
        self._execute_command = execute_command
        self._event_bus = event_bus

        self._capabilities = capabilities
        self._map_data: Final[MapData] = MapData(event_bus)
        self._last_image: str | None = None
        self._provisional_grid = ProvisionalMapGrid()
        self._unsubscribers: list[Callable[[], None]] = []

        async def on_map_set(event: MapSetEvent) -> None:
            if event.type == MapSetType.ROOMS:
                return

            for subset_id, subset in self._map_data.map_subsets.copy().items():
                if subset.type == event.type and subset_id not in event.subsets:
                    self._map_data.map_subsets.pop(subset_id, None)

        self._unsubscribers.append(event_bus.subscribe(MapSetEvent, on_map_set))

        async def on_map_subset(event: MapSubsetEvent) -> None:
            if (
                event.type != MapSetType.ROOMS
                and self._map_data.map_subsets.get(event.id, None) != event
            ):
                self._map_data.map_subsets[event.id] = event

        self._unsubscribers.append(event_bus.subscribe(MapSubsetEvent, on_map_subset))

        self._unsubscribers.append(
            event_bus.add_on_subscription_callback(
                MapChangedEvent, self._on_first_map_changed_subscription
            )
        )

        async def on_map_info(event: MapInfoEvent) -> None:
            self._map_data.set_map_info(event.info)

        self._unsubscribers.append(event_bus.subscribe(MapInfoEvent, on_map_info))

        if capabilities.grid is not None:

            async def on_grid(event: MapGridEvent) -> None:
                self._provisional_grid.update(event.data)

            self._unsubscribers.append(event_bus.subscribe(MapGridEvent, on_grid))

    # ---------------------------- METHODS ----------------------------

    async def _subscribe_minor_major_map_events(self) -> list[Callable[[], None]]:
        if (minor := self._capabilities.minor) is None:
            # Device sends the whole map outline in the MapInfo_V2 message and
            # doesn't support requesting it piece by piece.
            return []

        async def on_major_map(event: MajorMapEvent) -> None:
            async with asyncio.TaskGroup() as tg:
                for idx, value in enumerate(event.values):
                    if (
                        self._map_data.map_piece_crc32_indicates_update(idx, value)
                        and event.requested
                    ):
                        tg.create_task(
                            self._execute_command(minor.execute(idx, event.map_id))
                        )

        async def on_minor_map(event: MinorMapEvent) -> None:
            self._map_data.update_map_piece(event.index, event.value)

        return [
            self._event_bus.subscribe(MajorMapEvent, on_major_map),
            self._event_bus.subscribe(MinorMapEvent, on_minor_map),
        ]

    async def _on_first_map_changed_subscription(self) -> Callable[[], None]:
        """On first MapChanged subscription."""
        unsubscribers = await self._subscribe_minor_major_map_events()

        async def on_cached_info(event: CachedMapInfoEvent) -> None:
            used_map = next((m for m in event.maps if m.using), None)
            if used_map:
                self._map_data.set_rotation_angle(used_map.angle)

        cached_map_subscribers = self._event_bus.has_subscribers(CachedMapInfoEvent)
        unsubscribers.append(
            self._event_bus.subscribe(CachedMapInfoEvent, on_cached_info)
        )
        if cached_map_subscribers:
            # Request update only if there was already a subscriber before
            self._event_bus.request_refresh(CachedMapInfoEvent)

        async def on_position(event: PositionsEvent) -> None:
            self._map_data.update_positions(event.positions)

        unsubscribers.append(self._event_bus.subscribe(PositionsEvent, on_position))

        async def on_map_trace(event: MapTraceEvent) -> None:
            if event.start == 0:
                self._map_data.clear_trace_points()

            if data := event.data.strip():
                self._map_data.add_trace_points(data)

        unsubscribers.append(self._event_bus.subscribe(MapTraceEvent, on_map_trace))

        def unsub() -> None:
            for unsub in unsubscribers:
                unsub()

        return unsub

    def refresh(self) -> None:
        """Manually refresh map."""
        if not self._unsubscribers:
            raise MapError("Please enable the map first")

        # TODO make it nice
        # CachedMapInfoEvent also triggers MapInfo_V2, which carries the map
        # outline for devices without major/minor map support.
        self._event_bus.request_refresh(CachedMapInfoEvent)
        self._event_bus.request_refresh(PositionsEvent)
        self._event_bus.request_refresh(MapTraceEvent)
        if self._capabilities.major is not None:
            self._event_bus.request_refresh(MajorMapEvent)

    def get_svg_map(self) -> str | None:
        """Return map as SVG string."""
        if not self._unsubscribers:
            raise MapError("Please enable the map first")

        if self._last_image and not self._map_data.changed:
            _LOGGER.debug("[get_svg_map] No need to update")
            return self._last_image

        _LOGGER.debug("[get_svg_map] Begin")

        # Reset change before starting to build the SVG
        self._map_data.reset_changed()

        self._last_image = self._map_data.generate_svg()
        _LOGGER.debug("[get_svg_map] Finish")
        return self._last_image

    def get_provisional_svg_map(self, map_id: str) -> str | None:
        """Return the last assembled provisional grid for the requested map."""
        return self._provisional_grid.get_svg(map_id)

    async def teardown(self) -> None:
        """Teardown map."""
        for unsubscribe in self._unsubscribers:
            unsubscribe()
        self._unsubscribers.clear()
        self._map_data.teardown()
        self._provisional_grid = ProvisionalMapGrid()


@dataclass(frozen=True)
class WifiSignalGrid:
    """Native coverage grid, in column-major order, without UI colour conversion."""

    map_id: str
    width: int
    height: int
    pixel: int
    start_x: int
    start_y: int
    total_width: int
    total_height: int
    values: bytes

    def signal_at(self, x: int, y: int) -> int | None:
        """Return a measured native signal value, or None for an unmeasured cell."""
        if not (0 <= x < self.width and 0 <= y < self.height):
            return None
        value = self.values[x * self.height + y]
        return value if 10 <= value <= 60 else None


def decode_wifi_signal_grid(
    response: dict[str, Any], map_id: str
) -> WifiSignalGrid | None:
    """Decode the selected st grid from an authenticated map/all service response."""
    data = response.get("data")
    entries = data.get("data") if isinstance(data, dict) else None
    if response.get("code") != 0 or not isinstance(entries, list):
        return None
    for entry in entries:
        if (
            not isinstance(entry, dict)
            or str(entry.get("map_id")) != map_id
            or entry.get("rn") not in ("onMapInfo", "onMapInfo_V2")
            or entry.get("type") != "st"
        ):
            continue
        try:
            grid = orjson.loads(entry["data"])["body"]["data"]
            return decode_wifi_signal_data(grid, map_id)
        except KeyError, TypeError, ValueError:
            return None
    return None


def decode_wifi_signal_data(grid: dict[str, Any], map_id: str) -> WifiSignalGrid | None:
    """Decode the native grid body shared by service and device responses."""
    try:
        width, height = grid["width"], grid["height"]
        pixel = grid.get("pixelWidth", grid.get("pixel") or 50)
        start_x, start_y = grid.get("startX", 0), grid.get("startY", 0)
        total_width = grid.get("totalWidth", width)
        total_height = grid.get("totalHeight", height)
        geometry = (
            width,
            height,
            pixel,
            start_x,
            start_y,
            total_width,
            total_height,
        )
        if (
            not all(type(value) is int for value in geometry)
            or pixel <= 0
            or not 0 <= start_x < start_x + width <= total_width
            or not 0 <= start_y < start_y + height <= total_height
            or grid["length"] != width * height
        ):
            return None
        values = decompress_base64_data(grid["value"])
        if len(values) != width * height:
            return None
        return WifiSignalGrid(
            map_id,
            width,
            height,
            pixel,
            start_x,
            start_y,
            total_width,
            total_height,
            values,
        )
    except KeyError, TypeError, ValueError:
        return None


class ProvisionalMapGrid:
    """Assemble native grid fragments and reuse the existing map renderer."""

    def __init__(self) -> None:
        self._fragments: dict[int, str] = {}
        self._metadata: dict[str, Any] = {}
        self._map_id: str | None = None
        self._svg: str | None = None

    def update(self, data: dict[str, Any]) -> None:
        """Process a complete grid or a fragment of a grid."""
        value = data.get("value")
        if data.get("type") != "ol" or not isinstance(value, str):
            return
        metadata = {
            k: v for k, v in data.items() if k not in ("value", "index", "totalCount")
        }
        try:
            total = int(str(data.get("totalCount", 1)))
            index = int(str(data.get("index", 0))) if total > 1 else 0
        except ValueError:
            return
        if total < 1 or not 0 <= index <= total:
            return
        if total > 1:
            if "index" not in data:
                return
            metadata["totalCount"] = total
            if metadata != self._metadata or (
                index in self._fragments and self._fragments[index] != value
            ):
                self._fragments.clear()
                self._metadata = metadata
            self._fragments[index] = value
            if len(self._fragments) != total:
                return
            indices = sorted(self._fragments)
            if indices not in (list(range(total)), list(range(1, total + 1))):
                self._fragments.clear()
                return
            value = "".join(self._fragments[i] for i in indices)
        self._fragments.clear()
        self._metadata = {}
        try:
            self._render(metadata, value)
        except KeyError, TypeError, ValueError:
            _LOGGER.warning("Invalid provisional map grid")

    def _render(self, metadata: dict[str, Any], value: str) -> None:
        map_id = metadata["mid"]
        width, height = metadata["width"], metadata["height"]
        start_x, start_y = metadata["startX"], metadata["startY"]
        if (
            not isinstance(map_id, str)
            or metadata["totalWidth"] != 800
            or metadata["totalHeight"] != 800
            or metadata["pixel"] != 50
            or not all(type(v) is int for v in (width, height, start_x, start_y))
            or not (0 <= start_x < start_x + width <= 800)
            or not (0 <= start_y < start_y + height <= 800)
        ):
            return
        pixels = decompress_base64_data(value)
        if len(pixels) != width * height or metadata.get("length", len(pixels)) != len(
            pixels
        ):
            return
        # Both the native grid and the upstream tiles are column-major,
        # with y increasing from the bottom. H5 displays only values 1-6.
        grid = bytearray(800 * 800)
        for x in range(width):
            offset = (start_x + x) * 800 + start_y
            grid[offset : offset + height] = bytes(
                pixel if pixel <= 6 else 0
                for pixel in pixels[x * height : (x + 1) * height]
            )
        image = MapDataRs()
        for x in range(8):
            for y in range(8):
                tile = b"".join(
                    grid[
                        (x * 100 + column) * 800 + y * 100 : (x * 100 + column) * 800
                        + (y + 1) * 100
                    ]
                    for column in range(100)
                )
                if any(tile):
                    image.background_image.update_map_piece(
                        x * 8 + y, b64encode(zstd.compress(tile)).decode()
                    )
        self._svg = image.generate_svg([], [], RotationAngle.DEG_0)
        self._map_id = map_id

    def get_svg(self, map_id: str) -> str | None:
        """Return a rendered grid only for the corresponding map identifier."""
        return self._svg if map_id == self._map_id else None


class MapData:
    """Map data."""

    def __init__(self, event_bus: EventBus) -> None:
        self._changed: bool = False

        def on_change() -> None:
            self._changed = True
            event_bus.notify(MapChangedEvent(datetime.now(UTC)), debounce_time=1)

        self._on_change = on_change
        self._map_subsets: OnChangedDict[int, MapSubsetEvent] = OnChangedDict(on_change)
        self._positions: list[Position] = []
        self._rotation: RotationAngle = RotationAngle.DEG_0
        self._data = MapDataRs()
        self._room_handling = MapRoomHandling(event_bus, on_change)

    @property
    def changed(self) -> bool:
        """Indicate if data was changed."""
        return self._changed

    @property
    def map_subsets(self) -> dict[int, MapSubsetEvent]:
        """Return map subsets."""
        return self._map_subsets

    def reset_changed(self) -> None:
        """Reset changed value."""
        self._changed = False

    def add_trace_points(self, value: str) -> None:
        """Add trace points to the map data."""
        self._data.trace_points.add(value)
        self._on_change()

    def clear_trace_points(self) -> None:
        """Clear trace points."""
        self._data.trace_points.clear()
        self._on_change()

    def update_positions(self, value: list[Position]) -> None:
        """Update positions."""
        self._positions = value
        self._on_change()

    def update_map_piece(self, index: int, base64_data: str) -> None:
        """Update map piece."""
        if self._data.background_image.update_map_piece(index, base64_data):
            self._on_change()

    def map_piece_crc32_indicates_update(self, index: int, crc32: int) -> bool:
        """Return True if update is required."""
        return self._data.background_image.map_piece_crc32_indicates_update(
            index, crc32
        )

    def generate_svg(self) -> str | None:
        """Generate SVG image."""
        return self._data.generate_svg(
            list(self._map_subsets.values()),
            self._positions,
            self._rotation,
        )

    def set_map_info(self, base64_info: str) -> None:
        """Set compressed map info (parsing happens in Rust)."""
        self._data.map_info.set(base64_info)
        self._on_change()

    def set_rotation_angle(self, rotation: RotationAngle) -> None:
        """Set clockwise rotation angle for SVG image."""
        self._rotation = rotation
        self._on_change()

    def teardown(self) -> None:
        """Teardown map data."""
        self._room_handling.teardown()


class MapRoomHandling:
    """Room handling."""

    def __init__(self, event_bus: EventBus, on_change: Callable[[], None]) -> None:
        self._amount_rooms: int = 0
        self._rooms: OnChangedDict[int, Room] = OnChangedDict(on_change)
        self._unsubscribers: list[Callable[[], None]] = []
        self._map_id: str = ""

        async def on_map_set(event: MapSetEvent) -> None:
            if event.type != MapSetType.ROOMS:
                return

            self._map_id = event.map_id
            self._amount_rooms = len(event.subsets)
            for room_id in self._rooms.copy():
                if room_id not in event.subsets:
                    self._rooms.pop(room_id, None)

        self._unsubscribers.append(event_bus.subscribe(MapSetEvent, on_map_set))

        async def on_map_subset(event: MapSubsetEvent) -> None:
            if event.type != MapSetType.ROOMS or not event.name:
                return

            room = Room(event.name, event.id, event.coordinates)
            if self._rooms.get(event.id, None) != room:
                self._rooms[room.id] = room

                if len(self._rooms) == self._amount_rooms:
                    event_bus.notify(
                        RoomsEvent(self._map_id, list(self._rooms.values()))
                    )

        self._unsubscribers.append(event_bus.subscribe(MapSubsetEvent, on_map_subset))

    def teardown(self) -> None:
        """Teardown room handling."""
        for unsubscribe in self._unsubscribers:
            unsubscribe()
        self._unsubscribers.clear()
