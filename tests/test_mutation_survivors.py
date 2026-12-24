"""Behaviour that mutation testing showed no test was holding."""

from typing import Any

from pypilib.pypilib import Package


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
