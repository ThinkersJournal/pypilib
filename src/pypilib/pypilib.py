#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
    pypilib
    ~~~~~~~
    Provides Python code to work with the Python Package Index (PyPi).
    :copyright: (c) 2021 by Eric Evans.
    :license: MIT, see LICENSE for more details.
    The majority of the code in this file is from pypi_cli.  Those portions are:
    :copyright: (c) 2014 by Steven Loria.
    :license: MIT, see LICENSE for more details.
"""
from __future__ import division
import re
from typing import Callable, Union, Dict, Tuple, Any, List
from functools import cached_property
from collections import OrderedDict
import pydantic
import requests
from dateutil.parser import parse as dateparse

DEFAULT_PYPI = 'https://pypi.python.org/pypi'
PYPI_RE = re.compile('''^(?:(?P<pypi>https?://[^/]+/pypi)/)?
                        (?P<name>[-A-Za-z0-9_.]+)
                        (?:/(?P<version>[-A-Za-z0-9.]+))?$''', re.X)


def get_package(name_or_url: str, client: requests.sessions.Session) -> Union[Package, None]:
    m = PYPI_RE.match(name_or_url)
    if not m:
        return None
    pypi_url = m.group('pypi') or DEFAULT_PYPI
    name = m.group('name')
    return Package(name, pypi_url=pypi_url, client=client)


# Error Classes
# #############


class PackageError(Exception):
    pass

class NotFoundError(PackageError):
    pass


# API Wrapper
# ###########

class Package(object):
    """Package retrieves and contains all data from PyPi about a package."""

    def __init__(self, name: str, client: requests.sessions.Session, pypi_url: str = DEFAULT_PYPI):
        self.client = client or requests.Session()
        self.name = name
        self.url = '{pypi_url}/{name}/json'.format(pypi_url=pypi_url,
                                                   name=name)

    @cached_property
    def data(self) -> Dict[Union[str, bytes], Any]:
        """data is a dict that contains all data about a package from PyPi in JSON form."""
        resp = self.client.get(self.url)
        if resp.status_code == 404:
            raise NotFoundError('Package not found')
        retval = resp.json()
        if(isinstance(retval, dict)):
            return retval
        raise PackageError("SimpleJSON unable to parse package data")        

    @cached_property
    def versions(self) -> List[Union[str, bytes]]:
        """versions is a list of the versions of the package available on PyPi."""
        return [k for k, v in self.release_info]

    @cached_property
    def version_downloads(self) -> OrderedDict[str, Any]:
        """version_downloads is an OrderedDict containing each version associated with its number of downloads."""
        ret = OrderedDict()
        for release, info in self.release_info:
            download_count = sum(file_['downloads'] for file_ in info)
            ret[release] = download_count
        return ret

    @property
    def release_info(self) -> List[Tuple[str, Any]]:
        """release_info is a list containing tuples with each release's name and the associated release info."""
        release_info = self.data['releases']
        # filter out any versions that have no releases
        filtered = [(ver, releases) for ver, releases in release_info.items()
                    if len(releases) > 0]
        # sort by first upload date of each release
        return sorted(filtered, key=lambda x: x[1][0]['upload_time'])

    @cached_property
    def release_dates(self) -> OrderedDict[str, Any]:
        """release_dates is an OrderedDict containing each release and the date it was uploaded."""
        ret = OrderedDict()
        for release, info in self.release_info:
            if info:
                upload_time = dateparse(info[0]['upload_time'])
                ret[release] = upload_time
        return ret

    @cached_property
    def downloads(self) -> int:
        """downloads is an int containing the total number of downloads."""
        return sum(self.version_downloads.values())

    @cached_property
    def max_downloads_version(self) -> Tuple[Union[str, None], int]:
        """max_downloads_version is a tuple containing the version with the most downloads and how many downloads it has."""
        data = self.version_downloads
        if not data:
            return None, 0
        return max(data.items(), key=lambda item: item[1])

    @cached_property
    def min_downloads_version(self) -> Tuple[Union[str, None], int]:
        """min_downlods_version is a tuple containing the version with the least downloads and how many downloads it has."""
        data = self.version_downloads
        if not data:
            return (None, 0)
        return min(data.items(), key=lambda item: item[1])

    @cached_property
    def average_downloads_per_version(self) -> int:
        """average_downloads_per_version is an int containing the average number of downloads per version."""
        return int(self.downloads / len(self.versions))

    @property
    def author(self) -> str:
        """author is a string containing the author's name."""
        return self.data['info'].get('author')

    @property
    def description(self) -> str:
        """description is a string containing the description of the package."""
        return self.data['info'].get('description')

    @property
    def summary(self) -> str:
        """summary is a string containing the summary of the package."""
        return self.data['info'].get('summary')

    @property
    def author_email(self) -> str:
        """author_email is a string containing the author's email."""
        return self.data['info'].get('author_email')

    @property
    def maintainer(self) -> str:
        """maintainer is a string containing the maintainer's name."""
        return self.data['info'].get('maintainer')

    @property
    def maintainer_email(self) -> str:
        """maintainer_email is a string containing the maintainer's email."""
        return self.data['info'].get('maintainer_email')

    @property
    def license(self) -> str:
        """license is a string stating the license the package is under."""
        return self.data['info'].get('license')

    @property
    def downloads_last_day(self) -> int:
        """downloads_last_day is an int containing the number of downloads in the last day."""
        return self.data['info']['downloads']['last_day']

    @property
    def downloads_last_week(self) -> int:
        """downloads_last_week is an int containing the number of downloads in the last week."""
        return self.data['info']['downloads']['last_week']

    @property
    def downloads_last_month(self) -> int:
        """downloads_last_month is an int containing the number of downloads in the last month."""
        return self.data['info']['downloads']['last_month']

    @property
    def package_url(self) -> str:
        """package_url is a string containing the package's URL."""
        return self.data['info']['package_url']

    @property
    def home_page(self) -> str:
        """home_page is a string containing the package's home page."""
        return self.data['info'].get('home_page')

    @property
    def docs_url(self) -> str:
        """docs_url is a string containing the URL for the package's docs."""
        return self.data['info'].get('docs_url')

    def __repr__(self) -> str:
        return '<Package(name={0!r})>'.format(self.name)
