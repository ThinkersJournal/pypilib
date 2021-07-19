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

import re
from collections import OrderedDict
from datetime import datetime
from typing import Dict
from typing import List
from typing import Tuple
from typing import Union
from typing import Protocol
from abc import abstractmethod

import pydantic
import requests
from dateutil.parser import parse as dateparse

DEFAULT_PYPI = "https://pypi.python.org/pypi"
DEFAULT_CLIENT = requests.Session()
TIMEOUT = 5


# Error Classes
# #############


class PackageError(Exception):
    """PackageError - generic exception class for any package related error."""

    pass


class NotFoundError(PackageError):
    """NotFoundError is a PackageError for packages that don't exist."""

    pass


# Protocols for HTTP Clients
# ##########################

class HTTPResponse(Protocol):
    """Defines interface needed from HTTP Responses."""

    @abstractmethod
    def json() -> dict:
        raise NotImplementedError
        
class HTTPClient(Protocol):
    """Defines interface needed from HTTP Clients."""

    @abstractmethod
    def get(self, URL: str) -> HTTPResponse:
        raise NotImplementedError


# Warehouse(PyPi) JSON API Wrapper
# ################################


@pydantic.dataclasses.dataclass
class Package:
    """Package retrieves and contains all data from PyPi about a package."""

    # Create alias for the dict needed to store individual release data
    Release = dict[str, Union[str, dict[str, dict[str, int]], int, bool]]

    # Define fields of this dataclass
    info: Dict[str, Union[str, List[str], Dict[str, Union[int, str]]]]
    last_serial: int
    releases: Dict[str, List[Dict[str, Release]]]
    urls: List[Dict[str, Union[str, Dict[str, str], int, bool]]]

    def __init__(
        self,
        name: str,
        client: HTTPClient = DEFAULT_CLIENT,
        pypi_url: str = DEFAULT_PYPI,
    ):
        """__init__ populates a new Package class from PyPi.

        :param name: Name of package.
        :type name: str
        :param client: An HTTP Client, defaults to requests.Session()
        :type client: Any class with a get() method, optional
        :param pypi_url: PyPi URL, defaults to https://pypi.python.org/pypi
        :type pypi_url: str, optional
        :raises NotFoundError: when package isn't found.
        :raises PackageError: when there is an unknown package error.
        """
        
        self.name: str = name
        url = "{pypi_url}/{name}/json".format(pypi_url=pypi_url, name=name)
        resp = client.get(url, timeout=TIMEOUT)
        if resp.status_code == 404:
            raise NotFoundError("Package not found")
        data = resp.json()
        if isinstance(data, dict):
            self.info = data["info"]
            self.last_serial = data["last_serial"]
            self.releases = data["releases"]
            self.urls = data["urls"]
        else:
            raise PackageError("SimpleJSON unable to parse package data")

    def versions(self) -> List[str]:
        """versions returns a list of versions of the package on PyPi."""
        return list(self.releases.keys())

    def release_dates(self) -> OrderedDict[str, Dict[str, Union[str, datetime]]]:
        """release_dates returns release names, types, and upload dates/times.
        :return: Mapping from release names to package types to date/times
        :return_type: OrderedDict[str, Dict[str, datetime]]
        """
        ret = OrderedDict()
        for release_name in self.versions():
            for a_release_record in self.releases[release_name]:
                for a_file_release_record in a_release_record:
                    package_type = a_file_release_record["package_type"]
                    upload_time = a_file_release_record["upload_time"]
                    if isinstance(package_type, str) and isinstance(upload_time, str):
                        ret[release_name]["package_type"] = package_type
                        ret[release_name]["upload_time"] = dateparse(upload_time)
        return ret

    def author(self) -> str:
        """author returns a string containing the author's name."""
        author = self.info["author"]
        if isinstance(author, str):
            return author
        return ""

    def description(self) -> str:
        """description returns a string containing the package description."""
        description = self.info["description"]
        if isinstance(description, str):
            return description
        return ""

    def summary(self) -> str:
        """summary returns a string containing the summary of the package."""
        summary = self.info["summary"]
        if isinstance(summary, str):
            return summary
        return ""

    def author_email(self) -> str:
        """author_email returns a string containing the author's email."""
        author_email = self.info["author_email"]
        if isinstance(author_email, str):
            return author_email
        return ""

    def maintainer(self) -> str:
        """maintainer returns a string containing the maintainer's name."""
        maintainer = self.info["maintainer"]
        if isinstance(maintainer, str):
            return maintainer
        return ""

    def maintainer_email(self) -> str:
        """maintainer_email returns a string containing maintainer's email."""
        maintainer_email = self.info["maintainer_email"]
        if isinstance(maintainer_email, str):
            return maintainer_email
        return ""

    def license(self) -> str:
        """license returns a string stating the license of the package."""
        license = self.info["license"]
        if isinstance(license, str):
            return license
        return ""

    def package_url(self) -> str:
        """package_url returns a string containing the package's URL."""
        package_url = self.info["package_url"]
        if isinstance(package_url, str):
            return package_url
        return ""

    def home_page(self) -> str:
        """home_page returns a string containing the package's home page."""
        home_page = self.info["home_page"]
        if isinstance(home_page, str):
            return home_page
        return ""

    def docs_url(self) -> str:
        """docs_url returns a string of the URL for the package's docs."""
        docs_url = self.info["docs_url"]
        if isinstance(docs_url, str):
            return docs_url
        return ""

    def __repr__(self) -> str:
        """Returns a string detailing which package this is."""
        return "<Package(name={0!r})>".format(self.name)
