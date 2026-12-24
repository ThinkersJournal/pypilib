"""README statements added after a cold reader's guesses; each is checked against the code."""

import tomllib
from pathlib import Path
from typing import Any

import pydantic
import pytest

from pypilib.pypilib import Package

ROOT = Path(__file__).resolve().parent.parent


class Reply:
    status_code = 200

    def __init__(self, body: Any) -> None:
        self.body = body

    def json(self) -> Any:
        return self.body


class Client:
    def __init__(self, body: Any) -> None:
        self.body = body

    def get(self, url: str, timeout: float) -> Reply:
        return Reply(self.body)


def package(**info: Any) -> Package:
    return Package("demo", client=Client({"info": info, "releases": {}}))


@pytest.mark.parametrize("body", [[1, 2], 3, None])
def test_a_body_that_is_json_but_not_an_object_raises_validation_error(body: Any) -> None:
    with pytest.raises(pydantic.ValidationError) as caught:
        Package("demo", client=Client(body))

    assert isinstance(caught.value, ValueError)


@pytest.mark.parametrize(
    ("author_email", "expected"),
    [
        ("Ann <a@x.org>, Bo <b@x.org>", "Ann"),
        ("a@x.org, Bo <b@x.org>", "a@x.org, Bo"),
    ],
)
def test_author_is_the_text_before_the_first_angle_bracket(
    author_email: str, expected: str
) -> None:
    assert package(author=None, author_email=author_email).author() == expected


def test_release_dates_skip_files_without_a_type_and_allow_no_time() -> None:
    releases = {"1": [{"upload_time": "2024-02-03T09:53:09"}, {"packagetype": "sdist"}]}
    body = {"info": {}, "releases": releases}

    assert Package("demo", client=Client(body)).release_dates() == {
        "1": {"sdist": {"upload_time": None}}
    }


def test_installing_brings_click_pydantic_and_requests() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    names = {d.split(">")[0].split("=")[0].split("[")[0] for d in project["dependencies"]}

    assert names == {"click", "pydantic", "requests"}


def test_package_is_not_a_dictionary_beyond_keys_and_item_access() -> None:
    demo = package(a=1)

    assert "info" in demo.keys()
    assert demo["info"] == {"a": 1}
    assert "info" not in demo
    with pytest.raises(TypeError):
        len(demo)  # type: ignore[arg-type]
    assert not hasattr(demo, "get") and not hasattr(demo, "items")
    with pytest.raises(KeyError):
        demo["missing"]


def test_the_default_client_is_one_session_made_at_import() -> None:
    import inspect

    import requests

    from pypilib import pypilib

    default = inspect.signature(Package.__init__).parameters["client"].default
    assert isinstance(default, requests.Session)
    assert default is pypilib.DEFAULT_CLIENT


def test_yanked_files_are_listed_like_any_other() -> None:
    releases = {"1": [{"packagetype": "sdist", "yanked": True, "upload_time": "t"}]}
    body = {"info": {}, "releases": releases}

    assert Package("demo", client=Client(body)).release_dates() == {
        "1": {"sdist": {"upload_time": "t"}}
    }


@pytest.mark.parametrize(
    ("info", "expected"),
    [
        ({"author": "", "author_email": "Ann  <a@x.org>"}, "Ann"),
        ({"author": None, "author_email": "a@x.org"}, ""),
        ({"author": "Kim", "author_email": "Ann <a@x.org>"}, "Kim"),
    ],
)
def test_author_falls_back_only_when_empty_and_strips_spaces(
    info: dict[str, Any], expected: str
) -> None:
    assert package(**info).author() == expected
