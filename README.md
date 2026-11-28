# <img src="assets/logo.svg" alt="" width="36" align="top"> KilgorePX Free Proxy List

Free HTTP, HTTPS, and SOCKS5 proxies from the [KilgorePX public pool](https://proxy.thekilgore.com/free). Download the list without signing up or creating an API key.

[![Snapshot sync](https://github.com/Hungvip69/free-proxy-list/actions/workflows/sync.yml/badge.svg?branch=main)](https://github.com/Hungvip69/free-proxy-list/actions/workflows/sync.yml)
[![Public pool status](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fproxy.thekilgore.com%2Fapi%2Fportal%2Ffree&query=%24.state&label=public%20pool&color=315bc5)](https://proxy.thekilgore.com/free)
[![License: MIT](https://img.shields.io/badge/license-MIT-64748b)](LICENSE)

## Get the list

| GitHub raw file | Contents |
| --- | --- |
| [`proxies/all.txt`](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/proxies/all.txt) | Every entry, with its protocol prefix |
| [`proxies/http.txt`](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/proxies/http.txt) | HTTP entries |
| [`proxies/https.txt`](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/proxies/https.txt) | HTTPS entries |
| [`proxies/socks5.txt`](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/proxies/socks5.txt) | SOCKS5 entries |
| [`proxies.json`](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/proxies.json) | Every entry as compact JSON |
| [`proxies_pretty.json`](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/proxies_pretty.json) | The same JSON, indented |
| [`status.json`](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/status.json) | Pool state, entry counts, and next rotation at the last snapshot |

The individual text files use `username:password@host:port`, one entry per line. `all.txt` adds `http://`, `https://`, or `socks5://` so clients can tell the formats apart.

### Live downloads

GitHub Actions is scheduled every **5 minutes** and commits only when the snapshot changes. GitHub can delay scheduled runs and cache raw files. For the current list, download straight from KilgorePX:

[HTTPS](https://proxy.thekilgore.com/api/portal/free/proxies?format=url) · [HTTP](https://proxy.thekilgore.com/api/portal/free/proxies?format=http) · [SOCKS5](https://proxy.thekilgore.com/api/portal/free/proxies?format=socks5) · [JSON (default protocol)](https://proxy.thekilgore.com/api/portal/free/proxies?format=json) · [Live status](https://proxy.thekilgore.com/api/portal/free)

```bash
# Save the GitHub SOCKS5 snapshot.
curl -fsSL https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/proxies/socks5.txt \
  -o socks5.txt

# Use the first entry from the live HTTPS proxy list.
curl -fsSL 'https://proxy.thekilgore.com/api/portal/free/proxies?format=url' \
  -o https-proxies.txt &&
  curl --max-time 20 --proxy "$(head -n 1 https-proxies.txt)" https://example.com/
```

## JSON format

Both list files are arrays. A connection can appear once per supported protocol, so the total number of rows can exceed the number of connections. Entries are ordered by protocol and address.

```json
{
  "protocol": "https",
  "host": "gateway.example.com",
  "port": 8888,
  "username": "free-example.1",
  "password": "example"
}
```

`status.json` gives the source page, `state`, `next_rotation` in UTC, and `counts` for `http`, `https`, `socks5`, and `total`. `ready` means the public pool supplied a list when the mirror checked. The other states are `checking`, `empty`, `exhausted`, `disabled`, and `unavailable`.

## Availability

The public pool has up to 100 connections and 10 GB of shared traffic per release. Access normally rotates at midnight UTC. Old credentials stop working at rotation, and the pool can run out of traffic before then.

KilgorePX checks connections before publishing them. The mirror copies that list without ranking it or sending traffic through the proxies. When KilgorePX reports that the pool isn't ready, the next sync publishes empty lists. If the feed can't be reached or returns inconsistent lists, the workflow keeps the last complete snapshot and tries again on the next run. Check the live status if a saved list stops working.

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md) for local checks and how to report a bad snapshot. The mirror code and documentation use the [MIT License](LICENSE). Proxy access follows the rules on the [public pool page](https://proxy.thekilgore.com/free).

The file layout was inspired by [monosans/proxy-list](https://github.com/monosans/proxy-list).
