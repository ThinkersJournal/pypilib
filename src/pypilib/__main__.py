"""Command-line interface."""

from pprint import pprint

import click

from pypilib.pypilib import Package


@click.command()
@click.argument("package_name", required=False)
def main(package_name: str | None = None) -> None:
    """Run the pypilib CLI.

    With no PACKAGE_NAME, do nothing. Otherwise print the package repr, then the lines
    ``version:``, ``summary:``, ``home page:`` and ``author:``.
    """
    if package_name is None:
        return
    package = Package(package_name=package_name)
    pprint(package)
    info = package["info"]
    click.echo(f"version: {info.get('version') or ''}")
    click.echo(f"summary: {info.get('summary') or ''}")
    click.echo(f"home page: {package.home_page()}")
    click.echo(f"author: {package.author()}")


if __name__ == "__main__":
    main()
