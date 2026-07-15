#!/usr/bin/env python
# -*- coding: utf-8 -*-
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
:license: MIT, see LICENSE for more details.
"""
from __future__ import division

import json
from abc import abstractmethod
from typing import Any
from typing import Optional
from typing import Protocol

import requests
from pydantic import AnyUrl
from pydantic import BaseModel
from pydantic import HttpUrl
from pydantic import PositiveInt
from pydantic.dataclasses import dataclass

from . import pypi_model

DEFAULT_PYPI = "https://pypi.org/pypi/{package_name}/json"
DEFAULT_PYPI_HOST = "pypi.org"
DEFAULT_CLIENT = requests.Session()
HTTP_REQUEST_TIMEOUT = 5  # 5 seconds max to pull data from pypi


# Error Classes
# #############


class PackageError(Exception):
    """PackageError - generic exception class for any package related error."""

    pass


class NotFoundError(PackageError):
    """NotFoundError is a PackageError for packages that don't exist."""

    pass


@dataclass
class Package(BaseModel):
    """Represents a package from PyPI."""

    package_data: pypi_model.Model

    def __init__(
        self,
        package_name: str,
        pypi: Optional[AnyUrl] = None,
        client: "HTTPClient" = DEFAULT_CLIENT,
        time_out: PositiveInt = HTTP_REQUEST_TIMEOUT,
        **data: Any
    ) -> None:
        """Load package metadata from PyPI."""
        super().__init__(**data)
        if pypi is None:
            pypi = HttpUrl(
                url=DEFAULT_PYPI.format(package_name=package_name),
                scheme="https",
                host=DEFAULT_PYPI_HOST,
            )
        response = client.get(
            url=HttpUrl(
                url=pypi.format(package_name=package_name),
                scheme="https",
                host="pypi.org",
            )
        )
        json_data = response.json()
        self.package_data = json.loads(json_data)

    def get_author(self) -> str:
        """Return the package author."""
        return self.package_data.info.author


# Protocols for HTTP Clients
# ##########################


class HTTPResponse(Protocol):
    """Defines interface needed from HTTP Responses."""

    @abstractmethod
    def json(self) -> str:
        """Return the response body as JSON text."""
        raise NotImplementedError


class HTTPClient(Protocol):
    """Defines interface needed from HTTP Clients."""

    @abstractmethod
    def get(self, url: AnyUrl) -> HTTPResponse:
        """Fetch a URL and return a response object."""
        raise NotImplementedError
