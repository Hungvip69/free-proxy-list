# Contributing

The mirror reads the public KilgorePX feed and writes the files linked in the README. Edit `sync.py` to change the exports; the sync workflow regenerates them.

## Run the checks

Use Python 3.12 or later.

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m pytest
```

The tests use sample responses and make no network requests. To try the public feed without changing the checked-in files, run:

```bash
python sync.py --output snapshot
```

Maintainers can refresh `main` on demand from **Actions → Sync public proxy list → Run workflow**.

## Report a list issue

Include the raw file URL, the time you downloaded it in UTC, and the state from the [live status endpoint](https://proxy.thekilgore.com/api/portal/free). Link to the relevant [sync run](https://github.com/Hungvip69/free-proxy-list/actions/workflows/sync.yml) if you have it. Leave connection strings and credentials out of issue bodies and logs.
