"""Facts the README states about gaps a cold reader found, with no network access."""

from typing import Any

import pytest
from click.testing import CliRunner

from pypilib import NotFoundError, Package, PackageError, __main__


class Response:
    """A recorded index response."""

    def __init__(self, body: Any, status_code: int = 200) -> None:
        """Remember the body and HTTP status."""
        self.body = body
        self.status_code = status_code

    def json(self) -> Any:
        """Return the recorded body."""
        return self.body


class Client:
    """A client answering every request with one response."""

    def __init__(self, body: Any = None, status_code: int = 200) -> None:
        """Remember the response to give."""
        self.response = Response(body, status_code)

    def get(self, url: str, timeout: float) -> Response:
        """Answer with the recorded response."""
        return self.response


def make(body: dict[str, Any]) -> Package:
    return Package("demo", client=Client(body))


def test_not_found_message_names_the_package() -> None:
    with pytest.raises(NotFoundError) as excinfo:
        Package("demo", client=Client({}, status_code=404))
    assert str(excinfo.value) == "package not found: demo"


def test_package_error_is_never_raised_directly() -> None:
    with pytest.raises(PackageError) as excinfo:
        Package("demo", client=Client({}, status_code=404))
    assert type(excinfo.value) is NotFoundError


def test_versions_lists_prereleases_and_yanked_versions() -> None:
    package = make(
        {
            "releases": {
                "1.0": [{"upload_time": "2020-01-01T00:00:00", "yanked": True}],
                "2.0rc1": [{"upload_time": "2020-02-01T00:00:00"}],
                "3.0": [],
            }
        }
    )
    assert package.versions() == ["1.0", "2.0rc1", "3.0"]


def test_author_email_returns_the_first_bracketed_address() -> None:
    package = make({"info": {"author_email": "a@x, Bo <b@x>"}})
    assert package.author_email() == "b@x"


def test_repr_is_unquoted_name() -> None:
    assert repr(make({"info": {"name": "pip"}})) == "<Package(name=pip)>"


def run_main(client: Client) -> Any:
    original = __main__.Package
    __main__.Package = lambda package_name: Package(package_name, client=client)  # type: ignore[assignment,misc]
    try:
        return CliRunner().invoke(__main__.main, ["demo"])
    finally:
        __main__.Package = original  # type: ignore[misc]


def test_cli_version_line_is_info_version() -> None:
    result = run_main(Client({"info": {"name": "demo", "version": "9.8.7"}}))
    assert "version: 9.8.7\n" in result.output


def test_cli_exits_1_with_not_found_for_a_missing_package() -> None:
    result = run_main(Client({}, status_code=404))
    assert result.exit_code == 1
    assert isinstance(result.exception, NotFoundError)


def test_package_has_no_version_method_or_name_attribute() -> None:
    package = make({"info": {"name": "pip", "version": "1.0"}})
    assert not hasattr(package, "version")
    assert not hasattr(package, "name")
