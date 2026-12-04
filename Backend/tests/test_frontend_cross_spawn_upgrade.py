# tests/test_frontend_cross_spawn_upgrade.py
"""Regression guard for the cross-spawn security bump.

``cross-spawn`` is a transitive dependency pinned in
``frontend/package-lock.json``.  The frontend has no JavaScript test runner, so
this test guards the fixed version from the Python test suite (GHSA-ghv9-86vm-4v8m).
"""

import json
import re
from pathlib import Path

LOCKFILE = Path(__file__).resolve().parents[2] / "frontend" / "package-lock.json"
MINIMUM_VERSION = (7, 1, 0)


def _release_tuple(version: str) -> tuple:
    """Return the numeric release components of a semver string."""
    return tuple(int(part) for part in re.findall(r"\d+", version)[:3])


def test_frontend_lockfile_pins_fixed_cross_spawn_version():
    packages = json.loads(LOCKFILE.read_text())["packages"]

    entry = packages["node_modules/cross-spawn"]
    actual = entry["version"]
    assert _release_tuple(actual) >= MINIMUM_VERSION, (
        f"cross-spawn is pinned at {actual}, expected at least "
        f"{'.'.join(str(part) for part in MINIMUM_VERSION)}"
    )
