"""Behaviour that mutation testing showed no test was holding."""

import inspect
from typing import Any

import pytest

from pypilib.pypilib import HTTPClient, HTTPResponse, Package


class Response:
    """A response with a chosen status and package info."""

    def __init__(self, info: dict[str, Any], status_code: int) -> None:
        """Remember the reply."""
        self.info = info
        self.status_code = status_code

    def json(self) -> Any:
        """Return the body."""
        return {"info": self.info}


def package(status_code: int = 200, **info: Any) -> Package:
    """Load a package whose index entry holds ``info``."""

    class Client:
        def get(self, url: str, *, timeout: float) -> Response:
            return Response(info, status_code)

    return Package("demo", client=Client())


def test_only_404_means_not_found() -> None:
    assert package(status_code=500, summary="s").summary() == "s"


def test_an_email_with_one_angle_bracket_is_returned_as_is() -> None:
    assert package(author_email="odd>@example.org").author_email() == "odd>@example.org"


def test_links_fall_back_to_project_urls() -> None:
    urls = {"Homepage": "https://h.example", "Documentation": "https://d.example"}

    assert package(project_urls=urls).home_page() == "https://h.example"
    assert package(project_urls=urls).docs_url() == "https://d.example"


def test_project_urls_that_is_not_a_table_gives_no_link() -> None:
    assert package(project_urls=None).home_page() == ""
    assert package(project_urls=None).docs_url() is None


@pytest.mark.parametrize("protocol", [HTTPResponse, HTTPClient])
def test_a_subclass_must_implement_the_protocol_method(protocol):
    class Incomplete(protocol):
        pass

    with pytest.raises(TypeError, match="abstract"):
        Incomplete()


def test_the_client_protocol_takes_its_timeout_by_keyword_only():
    timeout = inspect.signature(HTTPClient.get).parameters["timeout"]

    assert timeout.kind is inspect.Parameter.KEYWORD_ONLY


def test_author_takes_the_first_name_from_several_addresses() -> None:
    listed = package(author=None, author_email="Ann <a@x.org>, Bo <b@x.org>")

    assert listed.author() == "Ann"


def test_maintainer_email_is_returned_as_sent() -> None:
    assert package(maintainer_email="Ann <a@x.org>").maintainer_email() == "Ann <a@x.org>"


def test_an_address_with_two_opening_brackets_keeps_what_follows_the_first() -> None:
    """The text is free-form on PyPI, so nothing rules this input out."""
    odd = package(author=None, author_email="Ann <a<b>@x.org>")

    assert odd.author_email() == "a<b"
    assert odd.author() == "Ann"


def test_author_email_is_the_text_inside_the_first_angle_pair_not_the_first_address() -> None:
    assert package(author_email="Ann <a@x>, Bo <b@x>").author_email() == "a@x"
    assert package(author_email="a@x, Bo <b@x>").author_email() == "b@x"
