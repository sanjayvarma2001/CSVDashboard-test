# tests/test_frontend_dependency_versions.py
"""Regression test for the frontend lockfile security bumps.

The frontend is a Next.js app whose vulnerable transitive dependencies are
pinned in ``frontend/package-lock.json``; there is no JavaScript test runner in
this repository, so this test guards the pinned versions from the Python test
suite.
"""

import json
import re
from pathlib import Path

LOCKFILE = Path(__file__).resolve().parents[2] / "frontend" / "package-lock.json"

# Minimum fixed versions for the CVEs addressed in this change.
FIXED_VERSIONS = {
    "brace-expansion": (1, 1, 17),
    "flatted": (3, 4, 0),
    "js-yaml": (4, 3, 0),
    "minimatch": (3, 1, 3),
    "source-map-js": (1, 2, 2),
}


def _release_tuple(version: str) -> tuple:
    """Return the numeric release components of a semver string."""
    return tuple(int(part) for part in re.findall(r"\d+", version)[:3])


def test_frontend_lockfile_pins_fixed_dependency_versions():
    packages = json.loads(LOCKFILE.read_text())["packages"]

    for name, minimum in FIXED_VERSIONS.items():
        entry = packages[f"node_modules/{name}"]
        actual = entry["version"]
        assert _release_tuple(actual) >= minimum, (
            f"{name} is pinned at {actual}, expected at least "
            f"{'.'.join(str(part) for part in minimum)}"
        )
