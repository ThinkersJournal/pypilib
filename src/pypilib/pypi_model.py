"""Pydantic model for PyPI project info."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from typing import Dict
from typing import List
from typing import Optional

from pydantic import BaseModel
from pydantic import validator
from pydantic.networks import AnyUrl
from pydantic.networks import EmailStr
from pydantic.types import PositiveInt


class Downloads(BaseModel):
    """Download counts."""

    last_day: PositiveInt
    last_month: PositiveInt
    last_week: PositiveInt


class ProjectUrls(BaseModel):
    """URLs used by the project."""

    Changelog: Optional[AnyUrl]
    Documentation: Optional[AnyUrl]
    Homepage: Optional[AnyUrl]
    Source: Optional[AnyUrl]


class Info(BaseModel):
    """Basic project info."""

    author: str
    author_email: EmailStr
    bugtrack_url: Optional[AnyUrl]
    classifiers: List[str]
    description: str
    description_content_type: str
    docs_url: Optional[AnyUrl]
    download_url: Optional[AnyUrl]
    downloads: Downloads
    home_page: Optional[AnyUrl]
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
    yanked_reason: Optional[str]


class Digests(BaseModel):
    """Digests for verifying downloads."""

    md5: bytes
    sha256: bytes

    @validator("md5")
    @staticmethod
    def validate_md5(value_of_md5: bytes) -> bytes:
        """Validate the MD5 digest length."""
        if len(value_of_md5) != 16:
            raise ValueError("md5 must be 128 bits in length")
        return value_of_md5

    @validator("sha256")
    @staticmethod
    def validate_sha256(value_of_sha256: bytes) -> bytes:
        """Validate the SHA256 digest length."""
        if len(value_of_sha256) != 32:
            raise ValueError("sha256 must be 256 bits in length")
        return value_of_sha256


class Release(BaseModel):
    """Information about a specific release."""

    comment_text: str
    digests: Digests
    downloads: PositiveInt
    filename: str
    has_sig: bool
    md5_digest: str
    packagetype: str
    python_version: str
    requires_python: Any
    size: PositiveInt
    upload_time: datetime
    upload_time_iso_8601: datetime
    url: AnyUrl
    yanked: bool
    yanked_reason: Optional[str]


class Url(BaseModel):
    """URLs and information about them."""

    comment_text: str
    digests: Digests
    downloads: int
    filename: str
    has_sig: bool
    md5_digest: bytes
    packagetype: str
    python_version: str
    requires_python: str
    size: PositiveInt
    upload_time: datetime
    upload_time_iso_8601: datetime
    url: AnyUrl
    yanked: bool
    yanked_reason: Optional[str]

    @validator("md5_digest")
    @staticmethod
    def validate_md5(value_of_md5: bytes) -> bytes:
        """Validate the MD5 digest length."""
        if len(value_of_md5) != 16:
            raise ValueError("md5 must be 128 bits in length")
        return value_of_md5


class Model(BaseModel):
    """Overall project model."""

    info: Info
    last_serial: int
    releases: Dict[str, Release]
    urls: List[Url]
