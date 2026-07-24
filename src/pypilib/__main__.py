"""Command-line interface."""

from pprint import pprint
from typing import Optional

import click
from pypilib.pypilib import Package


@click.command()
@click.argument("package_name", required=False)
def main(package_name: Optional[str] = None) -> None:
    """Run the pypilib CLI."""
    if package_name is None:
        return
    pprint(Package(package_name=package_name))


if __name__ == "__main__":
    main()
