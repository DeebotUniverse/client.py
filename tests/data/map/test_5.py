"""Map of a DEEBOT T80 OMNI with outline version 2.

The flat is invented, the format is the one sent by the bot.
"""

from __future__ import annotations

from deebot_client.events import RoomsEvent
from deebot_client.events.map import (
    CachedMapInfoEvent,
    Map,
    MapInfoEvent,
    MapSetEvent,
    MapSetType,
    MapSubsetEvent,
    MapTraceEvent,
    Position,
    PositionsEvent,
)
from deebot_client.models import Room
from deebot_client.rs.map import PositionType, RotationAngle

DEVICE_CLASS = "02qwum"
MAP_ID = "123456789"

EVENTS = [
    CachedMapInfoEvent(
        maps={
            Map(
                id=MAP_ID,
                name="Map 1",
                using=True,
                built=True,
                angle=RotationAngle.DEG_0,
            )
        }
    ),
    PositionsEvent(
        positions=[
            Position(type=PositionType.DEEBOT, x=310, y=3690, a=-92),
            Position(type=PositionType.CHARGER, x=300, y=3700, a=-90),
        ]
    ),
    MapInfoEvent(
        map_id=MAP_ID,
        info="KLUv/WDlAjUJAOIKGQ+wJQ8cWop2b8jOOWhLogRBIHRERKMRjbbtXjT4hDgWeui+38nS7m+9XsEqRo0nfegWYAJ5RboQZaT/3dMXJiN2u/nX1xiWtjcMpWVkjIHpYmUka6VLCg1llaZzdmgoSUYqABB/qJFlp5LCsB3QoqKyDRBIp4SmTQckWY0uGwVlM5pmFVH3GFjZsXb6AdCEiNxSdboT/Qro/pZVazKmhru4fkGhfSuWUPcwa5rY7zy/yDfeoQIMCx0fU1WU42wsl8OUFikF4NWE+0GTGXe5tXHQGvisbS7Wz5z8f84ykbHwt3S2AMKZ6nAURvWXJGLPSsCx5GOX0iZiHWYeyZ6BN7gYeUGH0DljZJFGAJEaemgh798oYburiVIgKfFNgQF84OMUVQ==",
    ),
    RoomsEvent(
        MAP_ID,
        [
            Room("Living room", 0, ""),
            Room("Kitchen", 1, ""),
            Room("Hallway", 2, ""),
            Room("Bedroom", 3, ""),
            Room("Bathroom", 4, ""),
            Room("Master bedroom", 7, ""),
        ],
    ),
    MapSubsetEvent(
        id=0,
        type=MapSetType.VIRTUAL_WALLS,
        coordinates="['4500', '3800', '4500', '2800', '5800', '2800', '5800', '3800']",
    ),
    MapSubsetEvent(
        id=1,
        type=MapSetType.VIRTUAL_WALLS,
        coordinates="['6200', '2000', '8800', '2000']",
    ),
    MapSetEvent(MapSetType.VIRTUAL_WALLS, [0, 1], MAP_ID),
    MapTraceEvent(
        start=0,
        total=33,
        data="XQAAAQClAAAAABQACYDUX97ABJsOyExb+T32qvhdzi0vjMKGjs8J3QD2Zd0uJWJEj+blc2V4jXK46B2WJ2ga7po6FLuObX6PW6J9gzhjwyD/88k1AA==",
    ),
]
