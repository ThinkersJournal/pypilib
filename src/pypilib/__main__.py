"""Command-line interface."""

from pprint import pprint

from pypilib.pypilib import Package

if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print(
            "Invocation from the command line takes exactly 1 parameter. "
            "The parameter should be the name of a package."
        )
        sys.exit(1)
    pprint(Package(package_name=sys.argv[1]))
    sys.exit(0)
