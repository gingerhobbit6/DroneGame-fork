"""The curl transport: it reads the last reply's headers, refuses anything but https, and is only used when asked for."""

import urllib.error
import urllib.request

import pytest

from mapbuild import curl_fetch, source_limits


def test_the_last_reply_after_redirects_is_the_one_used():
    dump = "HTTP/1.1 302 Found\r\nLocation: https://b/\r\n\r\nHTTP/2 200 \r\ncontent-length: 5\r\netag: \"abc\"\r\n\r\n"
    status, reason, headers = curl_fetch.last_headers(dump)
    assert status == 200 and headers["Content-Length"] == "5" and headers["ETag"] == '"abc"'


def test_a_dump_with_no_reply_is_refused():
    with pytest.raises(urllib.error.URLError):
        curl_fetch.last_headers("")


def test_the_command_holds_curl_to_https_and_sends_the_headers():
    request = urllib.request.Request("https://api.os.uk/x", headers={"User-Agent": "mapbuild"})
    command = curl_fetch.curl_command(request, "h.txt")
    assert command[command.index("--proto") + 1] == "=https" and command[command.index("--proto-redir") + 1] == "=https"
    assert "User-agent: mapbuild" in command and command[-2:] == ["--", "https://api.os.uk/x"]
    with pytest.raises(urllib.error.URLError):
        curl_fetch.curl_command(urllib.request.Request("http://api.os.uk/x"), "h.txt")


def test_curl_is_used_only_when_asked_for(monkeypatch):
    monkeypatch.delenv("MAPBUILD_CURL", raising=False)
    assert not any(isinstance(h, curl_fetch.CurlHTTPS) for h in source_limits.opener_handlers())
    monkeypatch.setenv("MAPBUILD_CURL", "1")
    assert any(isinstance(h, curl_fetch.CurlHTTPS) for h in source_limits.opener_handlers())
