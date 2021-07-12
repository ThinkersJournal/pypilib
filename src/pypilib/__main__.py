"""Command-line interface."""
import click


@click.command()
@click.version_option()
def main() -> None:
    """pypilib."""


if __name__ == "__main__":
    main(prog_name="pypilib")  # pragma: no cover
