"""Command-line interface."""
import click


@click.command()
@click.version_option()
def main() -> None:
    """pypilib."""
    print("This is a library.  Why are you running it at the command line?")


if __name__ == "__main__":
    main(prog_name="pypilib")  # pragma: no cover
