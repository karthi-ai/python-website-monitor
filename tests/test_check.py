import json
from unittest.mock import Mock, patch

import requests

import check


def test_check_site_returns_up():
    mock_response = Mock()
    mock_response.status_code = 200

    with patch("check.requests.get", return_value=mock_response):
        result = check.check_site("https://example.com")

    assert result["status"] == "UP"
    assert result["status_code"] == 200
    assert result["website"] == "https://example.com"


def test_check_site_returns_down_for_connection_error():
    with patch(
        "check.requests.get",
        side_effect=requests.exceptions.ConnectionError("Website unavailable"),
    ):
        result = check.check_site("https://invalid.example")

    assert result["status"] == "DOWN"
    assert result["status_code"] is None
    assert "error" in result


def test_read_sites_skips_blank_lines(tmp_path):
    sites_file = tmp_path / "sites.txt"
    sites_file.write_text(
        "https://google.com\n\nhttps://github.com\n   \n",
        encoding="utf-8",
    )

    result = check.read_sites(sites_file)

    assert result == [
        "https://google.com",
        "https://github.com",
    ]


def test_save_history_appends_results(tmp_path):
    history_file = tmp_path / "history.json"

    existing_history = [
        {
            "checked_at": "2026-12-29T10:00:00+05:30",
            "website": "https://google.com",
            "status": "UP",
            "status_code": 200,
            "response_time_ms": 100.0,
        }
    ]

    history_file.write_text(
        json.dumps(existing_history),
        encoding="utf-8",
    )

    new_results = [
        {
            "website": "https://github.com",
            "status": "UP",
            "status_code": 200,
            "response_time_ms": 150.0,
        }
    ]

    history = check.save_history(
        new_results,
        file_path=history_file,
        checked_at="2026-12-30T10:00:00+05:30",
    )

    assert len(history) == 2
    assert history[0]["website"] == "https://google.com"
    assert history[1]["website"] == "https://github.com"
    assert history[1]["checked_at"] == "2026-12-30T10:00:00+05:30"

    saved_history = json.loads(history_file.read_text(encoding="utf-8"))

    assert len(saved_history) == 2
