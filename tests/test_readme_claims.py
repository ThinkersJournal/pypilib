"""One test per behaviour sentence in the README, with no network access."""

from typing import Any

import pytest
from click.testing import CliRunner

from pypilib import __main__
from pypilib.pypilib import NotFoundError, Package

RESPONSE: dict[str, Any] = {
    "info": {
        "name": "demo",
        "author": "Ann Author",
        "author_email": "ann@example.org",
        "maintainer": "Max Maintainer",
        "maintainer_email": "max@example.org",
        "summary": "A summary",
        "description": "A description",
        "license": "MIT",
        "package_url": "https://example.org/package",
        "home_page": "https://example.org/home",
        "docs_url": "https://example.org/docs",
    },
    # Deliberately not in version order.
    "releases": {
        "2.0": [{"packagetype": "sdist", "upload_time": "2020-02-02T00:00:00"}],
        "10.0": [{"packagetype": "bdist_wheel", "upload_time": "2020-10-10T00:00:00"}],
        "1.0": [],
    },
}


class Response:
    """A recorded index response."""

    def __init__(self, status_code: int = 200) -> None:
        """Remember the HTTP status."""
        self.status_code = status_code

    def json(self) -> Any:
        """Return the recorded body."""
        return RESPONSE


class Client:
    """An HTTP client that records the URLs it is asked for."""

    def __init__(self, status_code: int = 200) -> None:
        """Start with no requests."""
        self.urls: list[str] = []
        self.timeouts: list[float] = []
        self.status_code = status_code

    def get(self, url: str, timeout: float) -> Response:
        """Record the URL and answer with the recorded response."""
        self.urls.append(url)
        self.timeouts.append(timeout)
        return Response(self.status_code)


@pytest.fixture
def package() -> Package:
    """A package read through the fake client."""
    return Package("demo", client=Client())


def test_fetches_the_pypi_json_url_when_created() -> None:
    client = Client()
    Package("demo", client=client)
    assert client.urls == ["https://pypi.org/pypi/demo/json"]


def test_pypi_argument_reads_another_index() -> None:
    client = Client()
    Package("demo", pypi="https://index.example/{package_name}.json", client=client)
    assert client.urls == ["https://index.example/demo.json"]


def test_time_out_is_passed_to_the_client() -> None:
    client = Client()
    Package("demo", client=client)
    Package("demo", client=client, time_out=30)
    assert client.timeouts == [5, 30]


def test_a_missing_package_raises_not_found() -> None:
    with pytest.raises(NotFoundError, match="demo"):
        Package("demo", client=Client(status_code=404))


def test_keys_and_items_are_the_top_level_of_the_response(package: Package) -> None:
    assert list(package.keys()) == ["info", "releases"]
    assert package["info"] == RESPONSE["info"]


def test_versions_keep_the_order_of_the_index(package: Package) -> None:
    assert package.versions() == ["2.0", "10.0", "1.0"]


def test_release_dates_are_by_version_and_package_type(package: Package) -> None:
    assert package.release_dates() == {
        "2.0": {"sdist": {"upload_time": "2020-02-02T00:00:00"}},
        "10.0": {"bdist_wheel": {"upload_time": "2020-10-10T00:00:00"}},
        "1.0": {},
    }


@pytest.mark.parametrize(
    "method",
    [
        "author",
        "author_email",
        "maintainer",
        "maintainer_email",
        "summary",
        "description",
        "license",
        "package_url",
        "home_page",
        "docs_url",
    ],
)
def test_method_returns_its_own_field(package: Package, method: str) -> None:
    assert getattr(package, method)() == RESPONSE["info"][method]


def test_command_prints_five_lines(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(__main__, "Package", lambda package_name: Package(
        package_name, client=Client()
    ))
    result = CliRunner().invoke(__main__.main, ["demo"])
    assert result.output.splitlines()[0] == "<Package(name=demo)>"
    assert len(result.output.splitlines()) == 5


@pytest.mark.parametrize("info", [{"author_email": None, "author": None}, {}])
def test_absent_or_null_author_fields_give_empty_strings(info: dict[str, Any]) -> None:
    package = Package("demo", client=Client())
    package.package_data = {"info": info}
    assert package.author() == ""
    assert package.author_email() == ""


def test_several_addresses_give_the_first() -> None:
    package = Package("demo", client=Client())
    package.package_data = {"info": {"author_email": "A <a@x.org>, B <b@x.org>"}}
    assert package.author_email() == "a@x.org"
    assert package.author() == "A"
