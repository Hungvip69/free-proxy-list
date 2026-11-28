import json

import pytest

import sync

ROTATION = 1_800_000_000
AUTH = "free-example.1:example"
HTTP = f"{AUTH}@gateway.example.com:8888"
SOCKS = f"{AUTH}@gateway.example.com:1080"


def pool(state="ready", rotation=ROTATION):
    return json.dumps(
        {
            "state": state,
            "published": 1,
            "server_time": rotation - 60,
            "next_rotation": rotation,
        }
    ).encode()


@pytest.fixture
def feed(monkeypatch):
    responses = {
        sync.STATUS_PATH: pool(),
        f"{sync.STATUS_PATH}/proxies?format=http": f"http://{HTTP}\n".encode(),
        f"{sync.STATUS_PATH}/proxies?format=url": f"https://{HTTP}\n".encode(),
        f"{sync.STATUS_PATH}/proxies?format=socks5": f"socks5://{SOCKS}\n".encode(),
    }

    def request(path, content_type):
        expected = "application/json" if path == sync.STATUS_PATH else "text/plain"
        assert content_type == expected
        response = responses[path]
        return response.pop(0) if isinstance(response, list) else response

    monkeypatch.setattr(sync, "request", request)
    return responses


def test_exports_all_formats_and_stays_identical_on_repeat(feed, tmp_path):
    status = sync.sync(tmp_path)
    assert status["counts"] == {"http": 1, "https": 1, "socks5": 1, "total": 3}
    assert status["connections"] == 1
    assert status["state"] == "ready"
    assert status["next_rotation"] == "2027-01-15T08:00:00Z"
    assert json.loads((tmp_path / "status.json").read_text()) == status
    assert (tmp_path / "proxies/http.txt").read_text() == f"{HTTP}\n"
    assert (tmp_path / "proxies/https.txt").read_text() == f"{HTTP}\n"
    assert (tmp_path / "proxies/socks5.txt").read_text() == f"{SOCKS}\n"
    assert (tmp_path / "proxies/all.txt").read_text().splitlines() == [
        f"http://{HTTP}",
        f"https://{HTTP}",
        f"socks5://{SOCKS}",
    ]
    compact = (tmp_path / "proxies.json").read_text()
    pretty = (tmp_path / "proxies_pretty.json").read_text()
    assert "\n" not in compact.strip()
    assert json.loads(compact) == json.loads(pretty)
    assert json.loads(compact)[2] == {
        "protocol": "socks5",
        "host": "gateway.example.com",
        "port": 1080,
        "username": "free-example.1",
        "password": "example",
    }
    original = {
        path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()
    }
    sync.sync(tmp_path)
    assert {path: path.read_bytes() for path in original} == original


def test_exhausted_pool_removes_previous_snapshot(feed, tmp_path):
    sync.sync(tmp_path)
    feed.clear()
    feed[sync.STATUS_PATH] = pool("exhausted")
    status = sync.sync(tmp_path)
    assert status["state"] == "exhausted"
    assert status["counts"]["total"] == 0
    assert status["connections"] == 0
    assert all(not path.read_bytes() for path in (tmp_path / "proxies").glob("*.txt"))
    assert json.loads((tmp_path / "proxies.json").read_text()) == []


def test_pool_exhausts_during_download(feed, tmp_path):
    feed[sync.STATUS_PATH] = [pool(), pool("exhausted")]
    feed[f"{sync.STATUS_PATH}/proxies?format=socks5"] = b""
    status = sync.sync(tmp_path)
    assert status["state"] == "exhausted"
    assert status["counts"]["total"] == 0


@pytest.mark.parametrize("change", ["rotation", "credentials", "malformed"])
def test_inconsistent_feed_leaves_the_last_snapshot(feed, tmp_path, change):
    sync.sync(tmp_path)
    original = {
        path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()
    }
    if change == "rotation":
        feed[sync.STATUS_PATH] = [pool(), pool(rotation=ROTATION + 86_400)]
    elif change == "credentials":
        other_password = SOCKS.replace(":example@", ":other@")
        feed[f"{sync.STATUS_PATH}/proxies?format=socks5"] = (
            f"socks5://{other_password}\n".encode()
        )
    else:
        feed[f"{sync.STATUS_PATH}/proxies?format=url"] = b"<html>unexpected page</html>"
    with pytest.raises(sync.FeedError):
        sync.sync(tmp_path)
    assert {path: path.read_bytes() for path in original} == original


def test_http_default_does_not_create_https_entries(feed, tmp_path):
    feed[f"{sync.STATUS_PATH}/proxies?format=url"] = f"http://{HTTP}\n".encode()
    status = sync.sync(tmp_path)
    assert status["counts"] == {"http": 1, "https": 0, "socks5": 1, "total": 2}
    assert (tmp_path / "proxies/https.txt").read_bytes() == b""
