"""ROADMAP rows 1 to 3: exports, a fuller command line, versions in release order."""

from typing import Any

import pytest
from click.testing import CliRunner

import pypilib
from pypilib import __main__
from pypilib.pypilib import Package

from .test_package import _RecordedClient


class _Reply:
    status_code = 200

    def __init__(self, data: Any) -> None:
        self.data = data

    def json(self) -> Any:
        return self.data


class _Client:
    def __init__(self, data: Any) -> None:
        self.data = data

    def get(self, url: str, timeout: float) -> _Reply:
        return _Reply(self.data)


def _file(kind: str, uploaded: str | None) -> dict[str, Any]:
    return {"packagetype": kind, "upload_time": uploaded}


def test_the_package_exports_its_public_names() -> None:
    assert pypilib.Package is Package
    assert pypilib.NotFoundError.__mro__[1] is pypilib.PackageError
    assert sorted(pypilib.__all__) == ["NotFoundError", "Package", "PackageError"]


def test_the_command_prints_the_name_line_then_version_summary_home_page_and_author(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        __main__,
        "Package",
        lambda package_name: Package(package_name, client=_RecordedClient()),
    )

    result = CliRunner().invoke(__main__.main, ["pip"])

    expected = Package("pip", client=_RecordedClient())
    assert result.output.splitlines() == [
        "<Package(name=pip)>",
        f"version: {expected['info']['version']}",
        f"summary: {expected.summary()}",
        f"home page: {expected.home_page()}",
        f"author: {expected.author()}",
    ]
    assert expected["info"]["version"] and expected.summary() and expected.author()


def test_the_command_prints_empty_values_for_missing_fields(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    data = {"info": {"name": "bare"}, "releases": {}}
    monkeypatch.setattr(
        __main__, "Package", lambda package_name: Package(package_name, client=_Client(data))
    )

    result = CliRunner().invoke(__main__.main, ["bare"])

    assert result.output.splitlines() == [
        "<Package(name=bare)>",
        "version: ",
        "summary: ",
        "home page: ",
        "author: ",
    ]


def _releases() -> Package:
    releases = {
        "2.0": [
            _file("sdist", "2020-05-01T00:00:00"),
            _file("bdist_wheel", "2020-04-30T00:00:00"),
        ],
        "2.1": [_file("sdist", "2020-04-30T12:00:00")],
        "1.0": [_file("sdist", "2019-01-01T00:00:00")],
        "3.0": [],
        "1.5": [_file("sdist", "2019-06-01T00:00:00")],
        "0.9": [_file("sdist", None)],
        "1.6": [_file("sdist", "2019-06-01T00:00:00")],
    }
    return Package("demo", client=_Client({"info": {"name": "demo"}, "releases": releases}))


def test_versions_are_oldest_first_by_their_earliest_file() -> None:
    # 2.0's earliest file is the wheel (2020-04-30); 1.5 and 1.6 tie and keep index order;
    # versions with no dated file (3.0 has none, 0.9 an undated one) come last, in index order.
    assert _releases().versions() == ["1.0", "1.5", "1.6", "2.0", "2.1", "3.0", "0.9"]


def test_release_dates_follow_the_order_of_versions() -> None:
    package = _releases()

    assert list(package.release_dates()) == package.versions()


def test_times_are_compared_as_the_strings_the_index_sends() -> None:
    # As instants "a" (05:00Z) is older than "b" (08:00Z); as strings "b" sorts first.
    releases = {
        "a": [_file("sdist", "2020-01-01T10:00:00+05:00")],
        "b": [_file("sdist", "2020-01-01T08:00:00+00:00")],
    }
    package = Package("demo", client=_Client({"info": {"name": "demo"}, "releases": releases}))

    assert package.versions() == ["b", "a"]
