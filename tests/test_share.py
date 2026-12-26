from contextlib import nullcontext

import httpx
import pytest

from downloadbot.download_process import resolve_instagram_share
from downloadbot.downloader import DownloadError
from downloadbot.url_policy import validate_url


@pytest.mark.parametrize(("status", "location", "error"), [
    (302, "https://www.instagram.com/reel/abc/?igsh=tracking", None),
    (302, "https://127.0.0.1/p/a/", "unavailable"),
    (302, "https://instagram.com/share/again/", "unavailable"),
    (302, "https://vimeo.com/123", "unavailable"),
    (200, "", "unavailable"),
    (429, "", "rate_limited"),
    (503, "", "network_error"),
])
def test_share(monkeypatch, status, location, error):
    url, platform = validate_url("https://instagram.com/share/Ab_9-?igsh=test")
    assert (url, platform) == ("https://www.instagram.com/share/Ab_9-/", "instagram")

    def stream(method, target, **kwargs):
        assert method == "GET" and target == url
        assert kwargs["trust_env"] is kwargs["follow_redirects"] is False
        return nullcontext(httpx.Response(status, headers={"location": location}))

    monkeypatch.setattr(httpx, "stream", stream)
    if error:
        with pytest.raises(DownloadError) as exc:
            resolve_instagram_share(url)
        assert exc.value.code == error
    else:
        assert resolve_instagram_share(url) == "https://www.instagram.com/reel/abc/"
