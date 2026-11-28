import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from urllib.parse import urlsplit

HOST = "proxy.thekilgore.com"
STATUS_PATH = "/api/portal/free"
PROTOCOLS = ("http", "https", "socks5")
POOL_STATES = {"ready", "checking", "empty", "exhausted", "disabled", "unavailable"}
MAX_BODY = 256 * 1024
PUBLIC_USER = re.compile(r"free-[A-Za-z0-9._~-]+")
PUBLIC_PASSWORD = re.compile(r"[A-Za-z0-9._~-]+")
PROXY_HOST = re.compile(r"[A-Za-z0-9.:-]+")


class FeedError(RuntimeError):
    """The public feed did not return a complete snapshot."""


@dataclass(frozen=True)
class Pool:
    state: str
    published: int
    next_rotation: str


@dataclass(frozen=True)
class Proxy:
    protocol: str
    host: str
    port: int
    username: str
    password: str

    def address(self) -> str:
        host = f"[{self.host}]" if ":" in self.host else self.host
        return f"{self.username}:{self.password}@{host}:{self.port}"


def request(path: str, content_type: str) -> bytes:
    connection = HTTPSConnection(HOST, timeout=20)
    try:
        connection.request(
            "GET",
            path,
            headers={
                "Accept": content_type,
                "User-Agent": "KilgorePX-Free-Proxy-List/1.0",
            },
        )
        with connection.getresponse() as response:
            if response.status != 200:
                raise FeedError(f"{path} returned HTTP {response.status}.")
            if response.headers.get_content_type() != content_type:
                raise FeedError(f"{path} returned an unexpected content type.")
            body = response.read(MAX_BODY + 1)
    except (HTTPException, OSError) as error:
        raise FeedError(f"{path} request failed ({type(error).__name__}).") from None
    finally:
        connection.close()
    if len(body) > MAX_BODY:
        raise FeedError(f"{path} exceeded the response size limit.")
    return body


def read_pool() -> Pool:
    body = request(STATUS_PATH, "application/json")
    try:
        status = json.loads(body)
        state = status["state"]
        count = status["published"]
        rotation = status["next_rotation"]
        if not isinstance(state, str) or state not in POOL_STATES:
            raise ValueError
        if type(count) is not int or not 0 <= count <= 100:
            raise ValueError
        if type(rotation) is not int or rotation <= 0:
            raise ValueError
        if state == "ready" and (
            count == 0 or not 0 < status["server_time"] < rotation
        ):
            raise ValueError
        next_rotation = (
            datetime.fromtimestamp(rotation, UTC).isoformat().replace("+00:00", "Z")
        )
    except (KeyError, OSError, OverflowError, TypeError, ValueError):
        raise FeedError("The public pool returned invalid status data.") from None
    return Pool(state, count, next_rotation)


def read_proxies(fmt: str, protocols: tuple[str, ...]) -> list[Proxy]:
    body = request(f"{STATUS_PATH}/proxies?format={fmt}", "text/plain")
    entries = []
    try:
        for line in body.decode("ascii").splitlines():
            url = urlsplit(line)
            host, port = url.hostname, url.port
            username, password = url.username, url.password
            if (
                url.scheme not in protocols
                or line != f"{url.scheme}://{url.netloc}"
                or not PROXY_HOST.fullmatch(host or "")
                or not port
                or not PUBLIC_USER.fullmatch(username or "")
                or not PUBLIC_PASSWORD.fullmatch(password or "")
            ):
                raise ValueError
            entries.append(Proxy(url.scheme, host, port, username, password))
        if len({entry.protocol for entry in entries}) != 1:
            raise ValueError
    except ValueError:
        raise FeedError(f"The public pool returned an invalid {fmt} list.") from None
    return sorted(entries, key=lambda entry: (entry.host, entry.port, entry.username))


def collect() -> tuple[Pool, dict[str, list[Proxy]]]:
    empty = {protocol: [] for protocol in PROTOCOLS}
    before = read_pool()
    if before.state != "ready":
        return before, empty

    try:
        http = read_proxies("http", ("http",))
        default = read_proxies("url", ("http", "https"))
        socks = read_proxies("socks5", ("socks5",))
    except FeedError:
        latest = read_pool()
        if latest.state != "ready":
            return latest, empty
        raise

    latest = read_pool()
    if latest.state != "ready":
        return latest, empty
    if before != latest:
        raise FeedError("The public pool changed while the lists were downloading.")

    credentials = {(entry.username, entry.password) for entry in http}
    for entries in (http, default, socks):
        pairs = {(entry.username, entry.password) for entry in entries}
        if (
            len(pairs) != latest.published
            or len(entries) != len(pairs)
            or pairs != credentials
        ):
            raise FeedError(
                "The public lists disagree on which connections are available."
            )

    https = default if default[0].protocol == "https" else []
    return latest, {"http": http, "https": https, "socks5": socks}


def sync(output: Path) -> dict:
    pool, lists = collect()
    entries = [entry for protocol in PROTOCOLS for entry in lists[protocol]]
    rows = [asdict(entry) for entry in entries]
    counts = {protocol: len(lists[protocol]) for protocol in PROTOCOLS}
    counts["total"] = len(rows)
    status = {
        "source": f"https://{HOST}/free",
        "state": pool.state,
        "next_rotation": pool.next_rotation,
        "connections": counts["http"],
        "counts": counts,
    }
    files = {
        f"proxies/{protocol}.txt": "".join(f"{entry.address()}\n" for entry in batch)
        for protocol, batch in lists.items()
    }
    files.update(
        {
            "proxies/all.txt": "".join(
                f"{entry.protocol}://{entry.address()}\n" for entry in entries
            ),
            "proxies.json": json.dumps(rows, separators=(",", ":")) + "\n",
            "proxies_pretty.json": json.dumps(rows, indent=2) + "\n",
            "status.json": json.dumps(status, indent=2) + "\n",
        }
    )
    (output / "proxies").mkdir(parents=True, exist_ok=True)
    for path, content in files.items():
        (output / path).write_text(content, encoding="utf-8", newline="\n")
    return status


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Mirror the KilgorePX public proxy list."
    )
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    try:
        status = sync(args.output)
    except (FeedError, OSError) as error:
        print(f"Sync failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(status))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
