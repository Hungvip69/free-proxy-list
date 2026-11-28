# Working on the mirror

`sync.py` builds the text and JSON files from the public feed. Make format changes there so the next refresh picks them up.

## Test a change

Use Python 3.12 or later.

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m pytest
```

The tests run against sample responses. To check the live feed, write the results to the ignored `snapshot/` directory:

```bash
python sync.py --output snapshot
```

## Refresh GitHub

Run `bash publish.sh` from a clean `main` checkout with write access to `origin`. The script pushes only when the export files differ. The scheduled publisher and the included GitHub workflow both use this command.

## Open a list issue

Link to the file you downloaded and give the time in UTC. If you still have the [live pool state](https://proxy.thekilgore.com/api/portal/free), include it too. The URL is enough to identify the file; leave the connection strings out of the report.
