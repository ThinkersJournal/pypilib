pypilib
=======

Read package metadata from the Python Package Index (PyPI). Work in progress: it is not
published to PyPI and its interface can change.

Usage
-----

.. code:: python

   from pypilib.pypilib import Package

   package = Package("pip")
   package.versions()

``Package(name)`` fetches ``https://pypi.org/pypi/<name>/json`` when it is created. Pass
``pypi=`` (a URL containing ``{package_name}``) to read another index, or ``client=`` to use
your own HTTP client; its ``get`` is called with ``url`` and ``timeout``. ``time_out`` is that
timeout in seconds (default 5). A response with status 404 raises
``pypilib.pypilib.NotFoundError``.

Methods:

- ``keys()`` and ``package["info"]``: the top level of the JSON response.
- ``versions()``: the release versions, in the order the index returns them.
- ``release_dates()``: upload time by version and package type.
- ``author()``, ``author_email()``, ``maintainer()``, ``maintainer_email()``
- ``summary()``, ``description()``, ``license()``
- ``package_url()``, ``home_page()``, ``docs_url()``

The ``pypilib <name>`` command prints only the package's name.

.. github-only

Development
-----------

Python 3.12 or newer and `uv <https://docs.astral.sh/uv/>`_:

.. code:: console

   $ uv sync
   $ uv run ruff check
   $ uv run mypy
   $ uv run pytest

The tests read ``pip`` from pypi.org, so they need network access.

See the `Contributor Guide <CONTRIBUTING.rst>`_.

License
-------

MIT, see `LICENSE.rst <LICENSE.rst>`_.

Credits
-------

``Package`` began from code in `@sloria <https://github.com/sloria>`_'s
`pypi-cli <https://github.com/sloria/pypi-cli>`_ (MIT, see
`THIRD-PARTY-NOTICES.rst <THIRD-PARTY-NOTICES.rst>`_). If you need a command line interface
to PyPI, give it a shot.

This project was generated from
`@cjolowicz <https://github.com/cjolowicz>`_'s
`Hypermodern Python Cookiecutter <https://github.com/cjolowicz/cookiecutter-hypermodern-python>`_
template.
