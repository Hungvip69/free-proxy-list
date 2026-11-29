# <img src="assets/logo.svg" alt="" width="36" align="top"> KilgorePX public proxies

The [KilgorePX public pool](https://proxy.thekilgore.com/free) publishes a list anyone can download. The connection strings already include the shared login, so you can import them without making an account.

[![Snapshot schedule: every 5 minutes](https://img.shields.io/badge/snapshot-every%205%20min-315bc5)](https://github.com/Hungvip69/free-proxy-list/commits/main/proxies/all.txt)
[![Public pool status](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fproxy.thekilgore.com%2Fapi%2Fportal%2Ffree&query=%24.state&label=public%20pool&color=315bc5)](https://proxy.thekilgore.com/free)
[![License: MIT](https://img.shields.io/badge/license-MIT-64748b)](LICENSE)

## Get your own proxy allowance

[Create a KilgorePX account](https://proxy.thekilgore.com/app?auth=register&utm_source=github_proxy_list&utm_medium=referral&utm_campaign=international_launch). One verified full Work.ink task adds **10 proxy connections, 1 GB of traffic, and 12 hours of access** to your account. Your dashboard shows your remaining traffic and time.

Already have an account? [Sign in to check your remaining access](https://proxy.thekilgore.com/app?auth=login&utm_source=github_proxy_list&utm_medium=referral&utm_campaign=international_launch&utm_content=returning_sign_in).

## Choose a download

| Protocol | GitHub snapshot | Direct from KilgorePX |
| --- | --- | --- |
| HTTP | [`proxies/http.txt`](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/proxies/http.txt) | [HTTP URLs](https://proxy.thekilgore.com/api/portal/free/proxies?format=http) |
| HTTPS | [`proxies/https.txt`](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/proxies/https.txt) | [HTTPS URLs](https://proxy.thekilgore.com/api/portal/free/proxies?format=url) |
| SOCKS5 | [`proxies/socks5.txt`](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/proxies/socks5.txt) | [SOCKS5 URLs](https://proxy.thekilgore.com/api/portal/free/proxies?format=socks5) |

Each GitHub protocol file has one `username:password@host:port` entry per line. Use [`proxies/all.txt`](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/proxies/all.txt) if your client accepts a mixed list. It includes the protocol on each line, as do the direct downloads.

For integrations, GitHub also has [`proxies.json`](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/proxies.json) and an [indented copy](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/proxies_pretty.json). The [live JSON download](https://proxy.thekilgore.com/api/portal/free/proxies?format=json) contains the pool's default protocol only.

### Try a connection

```bash
curl -fsSL 'https://proxy.thekilgore.com/api/portal/free/proxies?format=url' \
  -o kilgorepx-https.txt &&
  curl --max-time 20 --proxy "$(head -n 1 kilgorepx-https.txt)" https://example.com/
```

## When a list expires

The pool normally changes at midnight UTC. Each release has up to 100 connections and 10 GB of traffic shared by everyone. When the traffic runs out or the pool rotates, download a fresh list once [the live status](https://proxy.thekilgore.com/api/portal/free) is `ready`.

The mirror checks every **five minutes** and makes a commit when the list or its status changes. It uses the connections KilgorePX has already checked and orders them by address within each protocol. If the pool reports downtime or exhaustion, the next snapshot has no entries. A failed fetch leaves the last complete snapshot in place. Use the direct links if your client needs to skip the GitHub cache.

## Fields used by scripts

The two GitHub JSON lists contain the same array. One connection can have a row for each protocol, so count connections separately from rows.

```json
{
  "protocol": "https",
  "host": "gateway.example.com",
  "port": 8888,
  "username": "free-example.1",
  "password": "example"
}
```

Read [`status.json`](https://raw.githubusercontent.com/Hungvip69/free-proxy-list/main/status.json) for the published `connections`, row `counts` per protocol, and `next_rotation` in UTC. Its `state` describes the snapshot: `ready`, `checking`, `empty`, `exhausted`, `disabled`, or `unavailable`.

## Project notes

See [CONTRIBUTING.md](CONTRIBUTING.md) to report an outdated file or work on the publisher. The code and documentation are under the [MIT License](LICENSE). The [pool page](https://proxy.thekilgore.com/free) describes how proxy access works.

The per-protocol file layout follows [monosans/proxy-list](https://github.com/monosans/proxy-list).
