"""One test per public docstring claim in pypilib."""

import json
from typing import Any

import pytest
from click.testing import CliRunner

from pypilib import __main__
from pypilib.pypilib import (
    DEFAULT_CLIENT,
    HTTP_REQUEST_TIMEOUT,
    HTTPClient,
    HTTPResponse,
    NotFoundError,
    Package,
    PackageError,
)

_DATA = {
    "info": {
        "name": "demo",
        "version": "1.0",
        "summary": "A demo.",
        "home_page": "https://demo.example",
        "author": "Ann",
    },
    "releases": {},
}


class _Reply:
    def __init__(self, body: Any, status_code: int = 200) -> None:
        self.body = body
        self.status_code = status_code

    def json(self) -> Any:
        return self.body


class _Client:
    def __init__(self, body: Any, status_code: int = 200) -> None:
        self.reply = _Reply(body, status_code)
        self.calls: list[tuple[str, float]] = []

    def get(self, url: str, *, timeout: float) -> _Reply:
        self.calls.append((url, timeout))
        return self.reply


def test_package_error_is_an_exception_class() -> None:
    assert issubclass(PackageError, Exception)


def test_only_not_found_is_a_package_error_raised_for_a_404() -> None:
    with pytest.raises(PackageError) as caught:
        Package("nope", client=_Client({}, 404))
    assert type(caught.value) is NotFoundError


def test_init_formats_the_pypi_template_and_uses_the_given_timeout() -> None:
    client = _Client(_DATA)
    Package("demo", pypi="https://x.example/{package_name}.json", client=client, time_out=7)
    assert client.calls == [("https://x.example/demo.json", 7)]


def test_init_defaults_are_the_pypi_template_and_five_seconds() -> None:
    client = _Client(_DATA)
    Package("demo", client=client)
    assert client.calls == [("https://pypi.org/pypi/demo/json", 5)]
    assert HTTP_REQUEST_TIMEOUT == 5


def test_init_default_client_is_the_module_session(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _Client(_DATA)
    monkeypatch.setattr(DEFAULT_CLIENT, "get", client.get)
    assert Package("demo")["info"]["name"] == "demo"
    assert len(client.calls) == 1


def test_init_parses_a_json_string_body_again() -> None:
    package = Package("demo", client=_Client(json.dumps(_DATA)))
    assert package["info"]["name"] == "demo"


def test_package_is_a_model_holding_the_metadata_in_package_data() -> None:
    package = Package("demo", client=_Client(_DATA))
    assert package.package_data == _DATA


def test_http_response_json_returns_the_parsed_body() -> None:
    assert _Reply(_DATA).json() == _DATA
    package = Package("demo", client=_Client(_DATA))
    assert isinstance(package.package_data, dict)


def test_http_client_get_returns_the_object_whose_json_is_used() -> None:
    client: HTTPClient = _Client(_DATA)
    response: HTTPResponse = client.get("u", timeout=1)
    assert response.json() == _DATA
    assert Package("demo", client=client).package_data == _DATA


def test_main_does_nothing_without_a_package_name() -> None:
    result = CliRunner().invoke(__main__.main)
    assert result.exit_code == 0
    assert result.output == ""


def test_main_prints_the_repr_then_four_labelled_lines(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(DEFAULT_CLIENT, "get", _Client(_DATA).get)
    result = CliRunner().invoke(__main__.main, ["demo"])
    assert result.output.splitlines() == [
        "<Package(name=demo)>",
        "version: 1.0",
        "summary: A demo.",
        "home page: https://demo.example",
        "author: Ann",
    ]
