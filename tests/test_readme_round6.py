"""README statements on client=None, time_out, redirects, views, iteration, str and the CLI."""

from typing import Any

import pytest
import requests
from click.testing import CliRunner

from pypilib import NotFoundError, Package, __main__
from pypilib import pypilib as module


class Response:
    """A recorded index response."""

    def __init__(self, body: Any, status_code: int = 200) -> None:
        """Remember the body and status."""
        self.body = body
        self.status_code = status_code

    def json(self) -> Any:
        """Return the recorded body."""
        return self.body


class Client:
    """A client recording the keyword arguments of each get."""

    def __init__(self, body: Any = None, status_code: int = 200) -> None:
        """Remember the response to give."""
        self.response = Response(body, status_code)
        self.calls: list[dict[str, Any]] = []

    def get(self, **kwargs: Any) -> Response:
        """Record the call and answer."""
        self.calls.append(kwargs)
        return self.response


def make(body: Any) -> Package:
    return Package("demo", client=Client(body))


def test_client_none_raises_attribute_error() -> None:
    with pytest.raises(AttributeError):
        Package("demo", client=None)  # type: ignore[arg-type]


@pytest.mark.parametrize("value", [0, None, -3])
def test_time_out_is_passed_through_unvalidated(value: Any) -> None:
    client = Client({})
    Package("demo", client=client, time_out=value)
    assert client.calls[0]["timeout"] is value


def test_only_url_and_timeout_reach_the_client_and_default_session_does_not_retry() -> None:
    client = Client({})
    Package("demo", client=client)
    assert set(client.calls[0]) == {"url", "timeout"}
    assert isinstance(module.DEFAULT_CLIENT, requests.Session)
    adapter = module.DEFAULT_CLIENT.get_adapter("https://pypi.org/")
    assert adapter.max_retries.total == 0  # type: ignore[attr-defined]


def test_non_404_error_status_is_not_checked() -> None:
    package = Package("demo", client=Client({"message": "x"}, status_code=500))
    assert package["message"] == "x"


def test_keys_is_a_live_view() -> None:
    package = make({"a": 1})
    keys = package.keys()
    package.package_data["b"] = 2
    assert len(keys) == 2
    assert "b" in keys


def test_iterating_yields_field_tuples_not_keys() -> None:
    package = make({"a": 1})
    assert list(package) == [("package_data", {"a": 1})]


def test_same_date_means_identical_earliest_upload_time_string() -> None:
    releases = {
        "2": [{"upload_time": "2020-01-01T10:00:00"}],
        "1": [{"upload_time": "2020-01-01T09:00:00"}],
        "3": [{"upload_time": "2020-01-01T10:00:00"}],
    }
    assert make({"releases": releases}).versions() == ["1", "2", "3"]
    same_day_other_order = {
        "b": [{"upload_time": "2020-01-01T10:00:00"}],
        "a": [{"upload_time": "2020-01-01T11:00:00"}],
    }
    assert make({"releases": same_day_other_order}).versions() == ["b", "a"]
    identical = {
        "b": [{"upload_time": "2020-01-01T10:00:00"}],
        "a": [{"upload_time": "2020-01-01T10:00:00"}],
    }
    assert make({"releases": identical}).versions() == ["b", "a"]


def test_str_is_not_the_repr() -> None:
    package = make({"info": {"name": "X"}})
    assert repr(package) == "<Package(name=X)>"
    assert str(package) == "package_data={'info': {'name': 'X'}}"


def _run_cli(monkeypatch: pytest.MonkeyPatch, error: Exception | None, body: Any) -> Any:
    def fake(package_name: str) -> Package:
        if error is not None:
            raise error
        return Package(package_name, client=Client(body))

    monkeypatch.setattr(__main__, "Package", fake)
    return CliRunner().invoke(__main__.main, ["x"])


@pytest.mark.parametrize(
    "error", [NotFoundError("package not found: x"), requests.ConnectionError("down")]
)
def test_cli_error_is_uncaught_with_empty_stdout_and_exit_1(
    monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    result = _run_cli(monkeypatch, error, None)
    assert result.exit_code == 1
    assert result.stdout == ""
    assert result.exception is error


def test_package_cannot_be_built_from_package_data() -> None:
    with pytest.raises(TypeError):
        Package("x", package_data={}, client=Client({}))


def test_string_body_that_is_not_json_raises_valueerror_not_requestexception() -> None:
    import json

    with pytest.raises(json.JSONDecodeError) as caught:
        Package("x", client=Client("not json"))
    assert isinstance(caught.value, ValueError)
    assert not isinstance(caught.value, requests.RequestException)


@pytest.mark.parametrize("args", [["a", "b"], ["--foo"]])
def test_cli_usage_error_exits_2(args: list[str]) -> None:
    result = CliRunner().invoke(__main__.main, args)
    assert result.exit_code == 2
    assert "Error:" in result.output


def test_a_file_without_a_type_still_dates_its_version_in_versions() -> None:
    releases = {
        "1": [{"upload_time": "2024-05-01T00:00:00"}],
        "2": [{"packagetype": "sdist", "upload_time": "2025-01-01T00:00:00"}],
    }
    package = Package("demo", client=Client({"info": {}, "releases": releases}))
    assert package.versions() == ["1", "2"]


_NULL_FIELDS = {"maintainer": None, "maintainer_email": None, "license": None}


@pytest.mark.parametrize("method", ["maintainer", "maintainer_email", "license"])
@pytest.mark.parametrize("info", [{}, _NULL_FIELDS])
def test_maintainer_and_license_are_empty_string_when_missing_or_null(
    method: str, info: dict[str, Any]
) -> None:
    package = Package("demo", client=Client({"info": info, "releases": {}}))
    assert getattr(package, method)() == ""
