"""Annotations are evaluated here, so a broken annotation fails a test.

Python 3.14 does not evaluate annotations at import, so nothing else would notice.
"""

import inspect
import typing

from pypilib.__main__ import main
from pypilib.pypilib import Package


def test_every_annotation_in_package_can_be_evaluated():
    """Every method defined on Package has annotations that evaluate."""
    own = [m for m in vars(Package).values() if inspect.isfunction(m)]
    assert len(own) > 10
    for member in own:
        assert typing.get_type_hints(member) is not None, member.__name__


def test_the_command_annotations_can_be_evaluated():
    """The command callback has annotations that evaluate."""
    hints = typing.get_type_hints(main.callback)
    assert hints["package_name"] == (str | None)
    assert hints["return"] is type(None)


def test_docs_url_is_annotated_as_a_string_or_none():
    """docs_url says it returns a string or None."""
    assert typing.get_type_hints(Package.docs_url)["return"] == (str | None)


def test_running_the_module_starts_the_command():
    """`python -m pypilib --help` prints the usage, so the module guard runs main."""
    import subprocess
    import sys

    done = subprocess.run(
        [sys.executable, "-m", "pypilib", "--help"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Usage:" in done.stdout
