#!/usr/bin/env python
"""pypilib - Provides Python code to work with the Python Package Index (PyPi).

Searching for a package to access PyPi I was shocked to find that there wasn't
one available on PyPi.  The closest I found was pypi_cli which provided a
command line interface to PyPi.  Using pypi_cli as a starting reference, I
build pypilib to fill in this seemingly obvious omission in the python
ecosystem.

:copyright: (c) 2021 by Eric Evans.
:license: MIT, see LICENSE for more details.

Much of the inspiration for this came from Steven Loria's pypi_cli.
As a result, much of the __init__() code for the Package class is from pypi_cli
which is:

:copyright: (c) 2014 by Steven Loria.
:license: MIT, see THIRD-PARTY-NOTICES.rst.
"""

import json
from abc import abstractmethod
from typing import Any, Protocol

import requests
from pydantic import BaseModel, PositiveInt

DEFAULT_PYPI = "https://pypi.org/pypi/{package_name}/json"
DEFAULT_CLIENT = requests.Session()
HTTP_REQUEST_TIMEOUT = 5  # 5 seconds max to pull data from pypi


# Error Classes
# #############


class PackageError(Exception):
    """Base class for pypilib's package errors; only NotFoundError is raised today."""

    pass


class NotFoundError(PackageError):
    """Raised when PyPI answers 404 for the requested package name."""

    pass


class Package(BaseModel):
    """A package from PyPI: a pydantic model holding the JSON metadata in package_data."""

    package_data: dict[str, Any]

    def __init__(
        self,
        package_name: str,
        pypi: str | None = None,
        client: "HTTPClient" = DEFAULT_CLIENT,
        time_out: PositiveInt = HTTP_REQUEST_TIMEOUT,
        **data: Any,
    ) -> None:
        """Load package metadata from PyPI.

        The URL is ``pypi`` (default DEFAULT_PYPI) formatted with ``package_name`` and fetched
        with ``client.get`` (default a requests session) and ``time_out`` seconds (default 5).
        Raises NotFoundError on a 404 response. A response body that is a JSON string is
        parsed again.
        """
        if pypi is None:
            pypi = DEFAULT_PYPI
        response = client.get(url=pypi.format(package_name=package_name), timeout=time_out)
        if getattr(response, "status_code", None) == 404:
            raise NotFoundError(f"package not found: {package_name}")
        response_data = response.json()
        if isinstance(response_data, str):
            package_data = json.loads(response_data)
        else:
            package_data = response_data
        super().__init__(package_data=package_data, **data)

    def keys(self) -> Any:
        """Return top-level keys from package data."""
        return self.package_data.keys()

    def __getitem__(self, key: str) -> Any:
        """Return top-level value by key from package data."""
        return self.package_data[key]

    def versions(self) -> list[str]:
        """Return all release versions, oldest first.

        A version is dated by its earliest dated file. Versions with the same date keep the
        index order, and versions with no dated file come last, in index order.
        """
        releases = self.package_data.get("releases", {})
        dated: list[tuple[str, str]] = []
        undated: list[str] = []
        for version, files in releases.items():
            times = [f.get("upload_time") for f in files if f.get("upload_time")]
            if times:
                dated.append((min(times), version))
            else:
                undated.append(version)
        dated.sort(key=lambda pair: pair[0])
        return [version for _, version in dated] + undated

    def release_dates(self) -> dict[str, dict[str, dict[str, Any]]]:
        """Return upload times by version and package type."""
        release_dates: dict[str, dict[str, dict[str, Any]]] = {}
        releases = self.package_data.get("releases", {})
        for version in self.versions():
            release_dates[version] = {}
            for release in releases[version]:
                package_type = release.get("packagetype")
                if package_type is not None:
                    release_dates[version][package_type] = {
                        "upload_time": release.get("upload_time")
                    }
        return release_dates

    def author(self) -> str:
        """Return the package author."""
        author = self.package_data["info"].get("author")
        if author:
            return author
        author_email = self.package_data["info"].get("author_email") or ""
        if "<" in author_email:
            return author_email.split("<", maxsplit=1)[0].strip()
        return ""

    def description(self) -> str:
        """Return the package description."""
        return self.package_data["info"]["description"]

    def summary(self) -> str:
        """Return the package summary."""
        return self.package_data["info"]["summary"]

    def author_email(self) -> str:
        """Return the package author email."""
        author_email = self.package_data["info"].get("author_email") or ""
        if "<" in author_email and ">" in author_email:
            return author_email.split("<", maxsplit=1)[1].split(">", maxsplit=1)[0]
        return author_email

    def maintainer(self) -> str:
        """Return the package maintainer."""
        maintainer = self.package_data["info"].get("maintainer")
        return maintainer or ""

    def maintainer_email(self) -> str:
        """Return the package maintainer email."""
        maintainer_email = self.package_data["info"].get("maintainer_email")
        return maintainer_email or ""

    def license(self) -> str:
        """Return the package license."""
        license_value = self.package_data["info"].get("license")
        return license_value or ""

    def package_url(self) -> str:
        """Return the package URL."""
        return self.package_data["info"]["package_url"]

    def home_page(self) -> str:
        """Return the package home page."""
        home_page = self.package_data["info"].get("home_page")
        if home_page:
            return home_page
        project_urls = self.package_data["info"].get("project_urls", {})
        if isinstance(project_urls, dict):
            homepage_url = project_urls.get("Homepage")
            if homepage_url:
                return homepage_url
        return ""

    def docs_url(self) -> str | None:
        """Return the package docs URL."""
        docs_url = self.package_data["info"].get("docs_url")
        if docs_url:
            return docs_url
        project_urls = self.package_data["info"].get("project_urls", {})
        if isinstance(project_urls, dict):
            documentation_url = project_urls.get("Documentation")
            if documentation_url:
                return documentation_url
        return None

    def __repr__(self) -> str:
        """Return a compact package representation."""
        return f"<Package(name={self.package_data['info']['name']})>"


# Protocols for HTTP Clients
# ##########################


class HTTPResponse(Protocol):
    """Defines interface needed from HTTP Responses."""

    @abstractmethod
    def json(self) -> Any:
        """Return the parsed JSON body (a str body is parsed again by Package)."""
        raise NotImplementedError


class HTTPClient(Protocol):
    """Defines interface needed from HTTP Clients."""

    @abstractmethod
    def get(self, url: str, *, timeout: float) -> HTTPResponse:
        """Fetch a URL and return a response object."""
        raise NotImplementedError
