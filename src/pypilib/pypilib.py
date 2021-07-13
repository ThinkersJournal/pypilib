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
from typing import Callable, Union, Dict, Tuple, Any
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

    def __init__(self, name: str, client: requests.sessions.Session, pypi_url: str = DEFAULT_PYPI):
        self.client = client or requests.Session()
        self.name = name
        self.url = '{pypi_url}/{name}/json'.format(pypi_url=pypi_url,
                                                   name=name)

    @cached_property
    def data(self) -> Dict[Union[str, bytes], Any]:
        resp = self.client.get(self.url)
        if resp.status_code == 404:
            raise NotFoundError('Package not found')
        retval = resp.json()
        if(isinstance(retval, dict)):
            return retval
        raise PackageError("SimpleJSON unable to parse package data")        

    @cached_property
    def versions(self) -> list:
        """Return a list of versions, sorted by release datae."""
        return [k for k, v in self.release_info]

    @cached_property
    def version_downloads(self) -> dict:
        """Return a dictionary of version:download_count pairs."""
        ret = OrderedDict()
        for release, info in self.release_info:
            download_count = sum(file_['downloads'] for file_ in info)
            ret[release] = download_count
        return ret

    @property
    def release_info(self) -> list:
        release_info = self.data['releases']
        # filter out any versions that have no releases
        filtered = [(ver, releases) for ver, releases in release_info.items()
                    if len(releases) > 0]
        # sort by first upload date of each release
        return sorted(filtered, key=lambda x: x[1][0]['upload_time'])

    @cached_property
    def version_dates(self) -> dict:
        ret = OrderedDict()
        for release, info in self.release_info:
            if info:
                upload_time = dateparse(info[0]['upload_time'])
                ret[release] = upload_time
        return ret

    @cached_property
    def downloads(self) -> int:
        """Total download count.
        :return: A tuple of the form (version, n_downloads)
        """
        return sum(self.version_downloads.values())

    @cached_property
    def max_version(self) -> tuple:
        """Version with the most downloads.
        :return: A tuple of the form (version, n_downloads)
        """
        data = self.version_downloads
        if not data:
            return None, 0
        return max(data.items(), key=lambda item: item[1])

    @cached_property
    def min_version(self) -> Tuple[Union[str, None], int]:
        """Version with the fewest downloads."""
        data = self.version_downloads
        if not data:
            return (None, 0)
        return min(data.items(), key=lambda item: item[1])

    @cached_property
    def average_downloads(self) -> float:
        """Average number of downloads."""
        return int(self.downloads / len(self.versions))

    @property
    def author(self) -> str:
        return self.data['info'].get('author')

    @property
    def description(self) -> str:
        return self.data['info'].get('description')

    @property
    def summary(self) -> str:
        return self.data['info'].get('summary')

    @property
    def author_email(self) -> str:
        return self.data['info'].get('author_email')

    @property
    def maintainer(self) -> str:
        return self.data['info'].get('maintainer')

    @property
    def maintainer_email(self) -> str:
        return self.data['info'].get('maintainer_email')

    @property
    def license(self) -> str:
        return self.data['info'].get('license')

    @property
    def downloads_last_day(self) -> int:
        return self.data['info']['downloads']['last_day']

    @property
    def downloads_last_week(self) -> int:
        return self.data['info']['downloads']['last_week']

    @property
    def downloads_last_month(self) -> int:
        return self.data['info']['downloads']['last_month']

    @property
    def package_url(self) -> str:
        return self.data['info']['package_url']

    @property
    def home_page(self) -> str:
        return self.data['info'].get('home_page')

    @property
    def docs_url(self) -> str:
        return self.data['info'].get('docs_url')

    def __repr__(self) -> str:
        return '<Package(name={0!r})>'.format(self.name)
