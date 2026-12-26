import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_locked_docutils_has_the_tex_injection_fixes() -> None:
    """GHSA-c3cf-rq9c-2hg9 and GHSA-v94f-35v7-v735 are fixed in 0.23.1."""
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    versions = [p["version"] for p in lock["package"] if p["name"] == "docutils"]

    assert versions

    def numbers(version: str) -> tuple[int, ...]:
        match = re.match(r"\d+(\.\d+)*", version)
        assert match, version
        return tuple(int(part) for part in match.group().split("."))

    assert all(numbers(v) >= (0, 23, 1) for v in versions), versions
