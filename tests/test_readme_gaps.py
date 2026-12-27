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


def make(body: Any) -> Package:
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


@pytest.mark.parametrize(
    ("template", "error"),
    [
        ("http://x/{foo}", KeyError),
        ("http://x/{}", IndexError),
        ("http://x/{0}", IndexError),
        ("http://x/{", ValueError),
    ],
)
def test_a_bad_pypi_template_raises_what_str_format_raises(template: str, error: type) -> None:
    with pytest.raises(error):
        Package("demo", pypi=template, client=Client({"info": {}}))


def test_doubled_braces_in_the_pypi_template_are_literal() -> None:
    seen: list[str] = []

    class Spy(Client):
        def get(self, url: str, timeout: float) -> Response:
            seen.append(url)
            return super().get(url, timeout)

    Package("demo", pypi="http://x/{{a}}/{package_name}", client=Spy({"info": {}}))
    assert seen == ["http://x/{a}/demo"]


def test_package_is_a_pydantic_model_and_a_json_string_body_is_parsed_again() -> None:
    from pydantic import BaseModel, ValidationError

    assert issubclass(Package, BaseModel)
    assert make('{"info": {"name": "x"}}')["info"] == {"name": "x"}
    with pytest.raises(ValidationError):
        make("[1]")


def test_a_file_is_dated_only_if_upload_time_is_truthy() -> None:
    for empty in (None, ""):
        package = make(
            {
                "releases": {
                    "1": [{"upload_time": empty}],
                    "2": [{"packagetype": "sdist"}],
                    "3": [{"upload_time": "2021-01-01"}],
                }
            }
        )
        assert package.versions() == ["3", "1", "2"]


def test_author_email_needs_both_brackets_but_not_their_order() -> None:
    def email(value: str) -> str:
        return make({"info": {"author_email": value}}).author_email()

    assert email("a> <b") == "b"
    assert email("a>b<c") == "c"
    assert email("a<b") == "a<b"
    assert email("a>b") == "a>b"


def test_repr_raises_keyerror_without_info_or_name() -> None:
    for body in ({"error": "x"}, {"info": {}}):
        with pytest.raises(KeyError):
            repr(make(body))


def test_module_and_console_script_run_the_same_main() -> None:
    import tomllib
    from pathlib import Path

    path = Path(__file__).parents[1] / "pyproject.toml"
    pyproject = tomllib.loads(path.read_text("utf-8"))
    assert pyproject["project"]["scripts"]["pypilib"] == "pypilib.__main__:main"
    outputs = [
        CliRunner().invoke(__main__.main, ["--help"], prog_name=name).output
        for name in ("pypilib", "python -m pypilib")
    ]
    assert outputs[0] != outputs[1]
    normal = [o.replace("python -m pypilib", "pypilib") for o in outputs]
    assert normal[0] == normal[1]
