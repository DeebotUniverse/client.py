"""Tests for sensitive fields in nested network responses."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from deebot_client.logging_filter import get_logger

if TYPE_CHECKING:
    import pytest


def test_wifi_password_redaction(caplog: pytest.LogCaptureFixture) -> None:
    logger = get_logger(__name__)
    encrypted = "synthetic-encrypted"
    response = {
        "data": {
            "list": [
                {
                    "ssid": "test",
                    "password": "synthetic-encrypted",
                    "realPwd": "synthetic-clear",
                }
            ]
        }
    }
    with caplog.at_level(logging.DEBUG, logger=__name__):
        logger.debug("response=%s", response)
    assert "synthetic-encrypted" not in caplog.text
    assert "synthetic-clear" not in caplog.text
    assert "'password': '[REMOVED]'" in caplog.text
    assert "'realPwd': '[REMOVED]'" in caplog.text
    assert response["data"]["list"][0]["password"] == encrypted


def test_pairing_code_redaction(caplog: pytest.LogCaptureFixture) -> None:
    logger = get_logger(__name__)
    with caplog.at_level(logging.DEBUG, logger=__name__):
        logger.debug(
            "response=%s", {"pairingCode": "synthetic-pin", "qrcode": "synthetic-code"}
        )
    assert "synthetic-pin" not in caplog.text
    assert "synthetic-code" not in caplog.text
