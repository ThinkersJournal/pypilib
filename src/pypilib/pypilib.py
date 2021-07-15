#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
    pypilib
    ~~~~~~~
    Provides Python code to work with the Python Package Index (PyPi).
    :copyright: (c) 2021 by Eric Evans.
    :license: MIT, see LICENSE for more details.

    Much of the inspiration for this came from Steven Loria's pypi_cli.
    As a result, much of the __init__() code for the Package class is from pypi_cli which is:
    :copyright: (c) 2014 by Steven Loria.
    :license: MIT, see LICENSE for more details.
"""
from __future__ import division

import re
from collections import OrderedDict
from datetime import datetime
from functools import cached_property
from typing import Any
from typing import Callable
from typing import Dict
from typing import List
from typing import Tuple
from typing import Union

import pydantic
import requests
from dateutil.parser import parse as dateparse

DEFAULT_PYPI = "https://pypi.python.org/pypi"
PYPI_RE = re.compile(
    """^(?:(?P<pypi>https?://[^/]+/pypi)/)?
                        (?P<name>[-A-Za-z0-9_.]+)
                        (?:/(?P<version>[-A-Za-z0-9.]+))?$""",
    re.X,
)
TIMEOUT = 5


# Error Classes
# #############


class PackageError(Exception):
    pass


class NotFoundError(PackageError):
    pass


# Warehouse(PyPi) JSON API Wrapper
# ################################


@pydantic.dataclasses.dataclass
class Package:
    """Package retrieves and contains all data from PyPi about a package."""

    # Create alias for the dict needed to store individual release data
    Release = dict[str, Union[str, dict[str, dict[str, int]], int, bool]]

    info: Dict[str, Union[str, List[str], Dict[str, Union[int, str]]]]
    last_serial: int
    releases: OrderedDict[str, Package.Release]
    urls: List[Dict[str, Union[str, Dict[str, str], int, bool]]]

    def __init__(
        self,
        name_or_url: str,
        client: requests.sessions.Session,
        pypi_url: str = DEFAULT_PYPI,
    ):
        m = PYPI_RE.match(name_or_url)
        if not m:
            return None
        pypi_url = m.group("pypi") or DEFAULT_PYPI
        name = m.group("name")
        httpclient = client or requests.Session()
        self.name: str = name
        url = "{pypi_url}/{name}/json".format(pypi_url=pypi_url, name=name)
        resp = httpclient.get(url, timeout=TIMEOUT)
        if resp.status_code == 404:
            raise NotFoundError("Package not found")
        data = resp.json()
        if isinstance(data, dict):
            self.info = data["info"]
            self.last_serial = data["last_serial"]
            self.releases = data["releases"]
            self.urls = data["urls"]
        raise PackageError("SimpleJSON unable to parse package data")

    def versions(self) -> List[str]:
        """versions returns a list of the versions of the package available on PyPi."""
        return list(self.releases.keys())

    def version_downloads(self) -> OrderedDict[str, int]:
        """version_downloads returns an OrderedDict containing each version associated with its number of downloads."""
        ret = OrderedDict()
        for release_name in self.versions():
            download_count = self.releases[release_name]["downloads"]
            if isinstance(download_count, (int, str)):
                ret[release_name] = int(download_count)
        return ret

    def release_dates(self) -> OrderedDict[str, datetime]:
        """release_dates returns an OrderedDict containing each release and the date it was uploaded."""
        ret = OrderedDict()
        for release_name in self.releases.keys():
            upload_time = self.releases[release_name]["upload_time"]
            if self.releases[release_name] and isinstance(upload_time, str):
                ret[release_name] = dateparse(upload_time)
        return ret

    def downloads(self) -> int:
        """downloads returns an int containing the total number of downloads."""
        return sum(self.version_downloads().values())

    def max_downloads_version(self) -> Tuple[Union[str, None], int]:
        """max_downloads_version is a tuple containing the version with the most downloads and how many downloads it has."""
        data = self.version_downloads()
        if not data:
            return None, 0
        return max(data.items(), key=lambda item: item[1])

    def min_downloads_version(self) -> Tuple[Union[str, None], int]:
        """min_downlods_version returns a tuple containing the version with the least downloads and how many downloads it has."""
        if not self.version_downloads():
            return (None, 0)
        return min(self.version_downloads().items(), key=lambda item: item[1])

    def average_downloads_per_version(self) -> int:
        """average_downloads_per_version returns an int containing the average number of downloads per version."""
        return int(self.downloads() / len(self.versions()))

    def author(self) -> str:
        """author returns a string containing the author's name."""
        author = self.info["author"]
        if isinstance(author, str):
            return author
        return ""

    def description(self) -> str:
        """description returns a string containing the description of the package."""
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
        """maintainer_email returns a string containing the maintainer's email."""
        maintainer_email = self.info["maintainer_email"]
        if isinstance(maintainer_email, str):
            return maintainer_email
        return ""

    def license(self) -> str:
        """license returns a string stating the license the package is under."""
        license = self.info["license"]
        if isinstance(license, str):
            return license
        return ""

    def downloads_last_day(self) -> int:
        """downloads_last_day returns an int containing the number of downloads in the last day."""
        downloads = self.info["downloads"]
        if isinstance(downloads, dict):
            downloads_last_day = downloads["last_day"]
            if isinstance(downloads_last_day, (str, int)):
                return int(downloads_last_day)
        return 0

    def downloads_last_week(self) -> int:
        """downloads_last_week returns an int containing the number of downloads in the last week."""
        downloads = self.info["downloads"]
        if isinstance(downloads, dict):
            downloads_last_week = downloads["last_week"]
            if isinstance(downloads_last_week, (str, int)):
                return int(downloads_last_week)
        return 0

    def downloads_last_month(self) -> int:
        """downloads_last_month returns an int containing the number of downloads in the last month."""
        downloads = self.info["downloads"]
        if isinstance(downloads, dict):
            downloads_last_month = downloads["last_month"]
            if isinstance(downloads_last_month, (str, int)):
                return int(downloads_last_month)
        return 0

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
        """docs_url returns a string containing the URL for the package's docs."""
        docs_url = self.info["docs_url"]
        if isinstance(docs_url, str):
            return docs_url
        return ""

    def __repr__(self) -> str:
        return "<Package(name={0!r})>".format(self.name)
