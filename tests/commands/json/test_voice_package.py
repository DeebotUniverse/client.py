"""Native voice package and infrared demo contracts."""

from __future__ import annotations

from deebot_client.commands.json.display import StartIRRemoteDemo
from deebot_client.commands.json.voice import GetVoiceV2, SetVoiceV2
from deebot_client.events import VoicePackageEvent
from tests.helpers import get_request_json, get_success_body

from . import assert_command, assert_execute_command


async def test_voice_package_read() -> None:
    data = {
        "type": "fr",
        "vid": "voice1",
        "downloads": [{"type": "fr", "status": "dl"}],
    }
    response, firmware = get_request_json(get_success_body(data))
    await assert_command(
        GetVoiceV2(),
        response,
        (firmware, VoicePackageEvent(data)),
        device_class="298z64",
    )


async def test_voice_package_request() -> None:
    await assert_execute_command(
        SetVoiceV2(True, "fr", "voice1"), {"enable": 1, "type": "fr", "vid": "voice1"}
    )


async def test_ir_remote_demo() -> None:
    await assert_execute_command(StartIRRemoteDemo(), {"type": 18})
