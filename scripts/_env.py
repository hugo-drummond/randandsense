"""Credential loading for the Rands and Sense automation scripts.

Secrets are kept outside the repository so nothing sensitive is ever
committed. Values come from the shared env file, and a real environment
variable of the same name takes precedence — handy for one-off runs.
"""

import os
import sys
from pathlib import Path

ENV_FILE = Path.home() / "Desktop/Business Documents/Rands and Cents/env"

_cache = None


def _load():
    """Parse the env file once. Never logs or prints any value."""
    global _cache
    if _cache is not None:
        return _cache

    values = {}
    if ENV_FILE.exists():
        for raw in ENV_FILE.read_text().splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            name, _, value = line.partition("=")
            value = value.strip()
            # tolerate values wrapped in matching quotes
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                value = value[1:-1]
            values[name.strip()] = value.strip()

    _cache = values
    return _cache


def get(name, required=True):
    """Return the named credential, exiting with a clear message if absent."""
    value = os.environ.get(name) or _load().get(name)
    if not value and required:
        sys.exit(
            "ERROR: missing credential {0}.\n"
            "Add a line '{0}=...' to {1}, or export it as an "
            "environment variable.".format(name, ENV_FILE)
        )
    return value
