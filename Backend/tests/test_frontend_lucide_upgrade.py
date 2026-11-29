"""Regression guards for the lucide-react dependency upgrade.

The frontend upgrades lucide-react to 1.83.0, which drops several lab icons.
This test makes sure the pinned version is at least the upgraded version and
that the frontend does not import any of the icons removed by that release.
"""

import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
FRONTEND = REPO_ROOT / "frontend"

MINIMUM_VERSION = (1, 83, 0)

# Lab icons removed in lucide 1.83.0 (kebab-case as named by the release).
REMOVED_ICONS = {
    "bowl-chopsticks",
    "burger",
    "card-credit",
    "football",
    "pac-man-ghost",
}

LUCIDE_IMPORT = re.compile(r'import\s*\{([^}]*)\}\s*from\s*["\']lucide-react["\']')
KEBAB_TO_PASCAL = re.compile(r"(^|-)([a-z])")


def _version_tuple(value: str) -> tuple:
    match = re.match(r"\D*(\d+)\.(\d+)\.(\d+)", value)
    assert match, f"could not parse version: {value!r}"
    return tuple(int(part) for part in match.groups())


def _imported_icons(source: str) -> set:
    names = set()
    for match in LUCIDE_IMPORT.finditer(source):
        for raw in match.group(1).split(","):
            name = raw.strip().split(" as ")[0].strip()
            if name:
                names.add(name)
    return names


def _kebab_identifier(name: str) -> str:
    return KEBAB_TO_PASCAL.sub(lambda m: m.group(2).upper(), name)


def test_frontend_lucide_upgrade_is_safe():
    package = json.loads((FRONTEND / "package.json").read_text())
    pinned = package["dependencies"]["lucide-react"]
    assert _version_tuple(pinned) >= MINIMUM_VERSION, (
        f"lucide-react must be >= 1.83.0, found {pinned!r}"
    )

    lock = json.loads((FRONTEND / "package-lock.json").read_text())
    locked = lock["packages"]["node_modules/lucide-react"]["version"]
    assert _version_tuple(locked) >= MINIMUM_VERSION, (
        f"lockfile pins lucide-react {locked!r}, expected >= 1.83.0"
    )

    removed = {_kebab_identifier(name) for name in REMOVED_ICONS}
    ignored = {"node_modules", ".next", "out", "build"}
    sources = list(FRONTEND.rglob("*.ts")) + list(FRONTEND.rglob("*.tsx"))
    for source in sources:
        if ignored & set(source.parts):
            continue
        used_removed = _imported_icons(source.read_text()) & removed
        assert not used_removed, (
            f"{source.relative_to(REPO_ROOT)} imports removed lucide icons: "
            f"{sorted(used_removed)}"
        )
