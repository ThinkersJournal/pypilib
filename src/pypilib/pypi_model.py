"""pydantic model for pypi project info"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel
from pydantic.networks import AnyUrl, EmailStr


class Downloads(BaseModel):
    """Download counts"""

    last_day: int
    last_month: int
    last_week: int


class ProjectUrls(BaseModel):
    """URLs used by the project"""

    Changelog: Optional[AnyUrl]
    Documentation: Optional[AnyUrl]
    Homepage: Optional[AnyUrl]
    Source: Optional[AnyUrl]


class Info(BaseModel):
    """Basic project info"""

    author: str
    author_email: EmailStr
    bugtrack_url: AnyUrl
    classifiers: List[str]
    description: str
    description_content_type: str
    docs_url: AnyUrl
    download_url: AnyUrl
    downloads: Downloads
    home_page: str
    keywords: str
    license: str
    maintainer: str
    maintainer_email: EmailStr
    name: str
    package_url: AnyUrl
    platform: str
    project_url: AnyUrl
    project_urls: ProjectUrls
    release_url: AnyUrl
    requires_dist: Any
    requires_python: str
    summary: str
    version: str
    yanked: bool
    yanked_reason: Any


class Digests(BaseModel):
    """Digests for verifying downloads"""

    md5: str
    sha256: str


class Release(BaseModel):
    """Information about a specific release"""

    comment_text: str
    digests: Digests
    downloads: int
    filename: str
    has_sig: bool
    md5_digest: str
    packagetype: str
    python_version: str
    requires_python: Any
    size: int
    upload_time: str
    upload_time_iso_8601: str
    url: AnyUrl
    yanked: bool
    yanked_reason: Any


class Url(BaseModel):
    """URLs and information about them"""

    comment_text: str
    digests: Digests
    downloads: int
    filename: str
    has_sig: bool
    md5_digest: str
    packagetype: str
    python_version: str
    requires_python: str
    size: int
    upload_time: str
    upload_time_iso_8601: str
    url: AnyUrl
    yanked: bool
    yanked_reason: Any


class Model(BaseModel):
    """Overall project model"""

    info: Info
    last_serial: int
    releases: Dict[str, Release]
    urls: List[Url]
