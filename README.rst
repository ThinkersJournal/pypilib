pypilib
=======

Read package metadata from the Python Package Index (PyPI). Work in progress: it is not
published to PyPI and its interface can change.

Install
-------

Python 3.13 or newer; ``pip install .`` also installs ``click``, ``pydantic`` and ``requests``:

.. code:: console

   $ git clone https://github.com/ThinkersJournal/pypilib
   $ cd pypilib
   $ pip install .

Usage
-----

.. code:: python

   from pypilib.pypilib import NotFoundError, Package

   try:
       package = Package("pip")
   except NotFoundError:
       raise SystemExit("no such package")
   print(package.versions())

``Package``, ``PackageError`` and ``NotFoundError`` can be imported from ``pypilib`` itself
(``from pypilib import Package``) or from ``pypilib.pypilib``. There is
no async interface, and ``Package`` has no ``version()`` method or ``name`` attribute: read
``package["info"]["version"]`` and ``package["info"]["name"]``.

``Package(package_name, pypi=None, client=<shared session>, time_out=5)`` fetches once, when it is
created, and keeps that response; make a new ``Package`` to refresh it. It cannot be built from data you already hold: passing ``package_data=`` raises ``TypeError``. ``Package`` is a pydantic ``BaseModel`` whose one field is
``package_data`` (a dictionary); a JSON string returned by ``response.json()`` is parsed again with ``json.loads``.

- ``pypi``: another index, as a URL filled in with ``str.format(package_name=...)``. The default
  is ``https://pypi.org/pypi/{package_name}/json``. The name is inserted as given (not quoted or
  normalised), and the
  index must answer in PyPI's JSON shape. A URL with no ``{package_name}`` is used as it is; any
  other named field such as ``{foo}`` raises ``KeyError`` (``{}`` and ``{0}`` raise ``IndexError``,
  an unmatched brace ``ValueError``, and ``{{`` and ``}}`` give literal braces, all as in ``str.format``).
- ``client``: your own HTTP client, by default a shared ``requests.Session`` created when the module
  is imported (no thread-safety is promised). It is an object with a ``get`` method, called as
  ``get(url=..., timeout=...)``, and must return an object with ``json()``. A ``status_code``
  attribute, if present, is used to detect 404. ``client=None`` does not select the default: it raises
  ``AttributeError``, so leave the argument out.
- ``time_out``: seconds passed to the client as ``timeout``, as given and not validated (``0`` or ``None`` reach the client unchanged).

Errors: status 404 raises ``NotFoundError`` (a subclass of ``PackageError``, in the same
module). Its message is ``package not found: <name>``, and ``Package`` never raises
``PackageError`` itself. Nothing else is checked or wrapped (the default client follows redirects and does not retry): connection errors, timeouts and a body that is not
JSON raise the client's own exceptions, and another error status with a JSON body is not
detected: its body is stored like any other, so ``versions()`` returns ``[]`` if it has no
``releases`` and the methods that read ``info`` raise ``KeyError``. With the default client,
catch ``requests.RequestException``, which also covers a body that is not JSON. A body that is JSON but not an object (a list, a number or null) raises pydantic's ``ValidationError`` (a ``ValueError``), which it does not cover; neither does it cover the ``json.JSONDecodeError`` (also a ``ValueError``) raised when a custom client's ``json()`` returns a string that is not JSON.

Methods:

- ``package.keys()`` and ``package["info"]``: the top level of the JSON response, as a live dictionary
  keys view (it shows later changes to the stored data) and as the value under that key; an unknown key raises ``KeyError``. Nothing else of a
  dictionary is provided: ``"info" in package`` is ``False`` (use ``"info" in package.keys()``),
  ``len(package)`` raises ``TypeError``, and there is no ``get`` or ``items``. Iterating a ``Package`` yields pydantic field tuples such as ``('package_data', {...})``, not keys.
- ``versions()``: a list of version strings, oldest first, including releases with no files, pre-releases and yanked ones (nothing is filtered out). A
  version is dated by its earliest file with an ``upload_time``; the times are compared as the
  strings the index sends. A file counts as dated only if its ``upload_time`` is truthy, so a missing, null or empty-string
  ``upload_time`` is ignored for dating, and a version with no such file is undated. Versions whose earliest ``upload_time`` strings are identical keep the index order, and versions with no
  dated file come last, in index order.
- ``release_dates()``: ``{version: {package_type: {"upload_time": str}}}``, with the versions in the
  order of ``versions()``, where
  ``package_type`` is for example ``"sdist"`` or ``"bdist_wheel"``. If a version has several
  files of one type, the last one listed wins. A file with no ``packagetype`` is skipped. The time is the string the index sends (``None`` if it sends none); pypi.org
  sends UTC without an offset, as in ``2024-02-03T09:53:09``. A version with no files maps to ``{}``. Yanked files are listed like any other.
- ``author()``: the ``author`` field, or else (when ``author`` is empty, missing or null) the text before the first ``<`` in ``author_email``, without surrounding spaces,
  (``Ann <a@x>, Bo <b@x>`` gives ``Ann``; ``a@x, Bo <b@x>`` gives ``a@x, Bo``), or else ``""`` (also when ``author_email`` has no ``<``). A missing or null
  field counts as empty, here and in every method that falls back to ``""`` or ``None``; ``summary()``, ``description()`` and
  ``package_url()`` do not fall back: they return a null as sent and raise ``KeyError`` when the field is missing.
- ``author_email()``: if ``author_email`` contains both ``<`` and ``>`` anywhere (in either order), the text after the
  first ``<`` up to the first ``>`` after it, or to the end if none follows (``Ann <a@x>, Bo <b@x>`` gives ``a@x``;
  ``a@x, Bo <b@x>`` gives ``b@x``; ``a> <b`` gives ``b``); otherwise the field as sent, or ``""`` if it is missing or null.
- ``maintainer()``, ``maintainer_email()``, ``license()``: the field as sent (an address is not
  extracted), or ``""``.
- ``summary()``, ``description()``, ``package_url()``: the field exactly as the index sends it, so ``None``
  for a JSON null and ``KeyError`` if the field is missing.
- ``home_page()``: the ``home_page`` field, or else ``project_urls["Homepage"]``, or else ``""``.
- ``docs_url()``: the ``docs_url`` field, or else ``project_urls["Documentation"]``, or else
  ``None``.
  For both, a missing, null or non-mapping ``project_urls`` counts as empty, and the key is matched
  exactly (``"homepage"`` is not ``"Homepage"``).
- ``repr(package)`` is ``<Package(name=pip)>``: the name from ``info``, as the index spells it, unquoted. It raises ``KeyError`` if ``info`` or ``name`` is missing (for example a stored non-404 error body), so ``pprint`` and logging of such a ``Package`` fail too. ``str(package)`` is not the repr: it prints ``package_data={...}`` with the whole dictionary. The stored response is not
  copied: ``package["info"]`` is the same dictionary each time, so changing it changes what the
  methods read.

The command ``pypilib <name>`` fetches the package and prints ``<Package(name=...)>``, using the
name as the index spells it, then four lines: ``version: ``, ``summary: ``, ``home page: `` and
``author: `` (each empty if the index has no value; ``home page`` and ``author`` are the
methods of those names). It has no options besides ``--help``, prints nothing and exits 0
without a name, an extra argument or an unknown option is a usage error (message on stderr, exit 2), and any uncaught error (a missing package, a network error, a body that is not JSON) prints a traceback to stderr, leaves stdout empty and exits 1. The ``version:`` line is
``package["info"]["version"]``.
``python -m pypilib <name>`` and the ``pypilib`` console script run the same command with the same output and exit
codes; only the program name in the ``--help`` and usage-error text differs.

.. github-only

Development
-----------

Python 3.13 or newer and `uv <https://docs.astral.sh/uv/>`_:

.. code:: console

   $ uv sync
   $ uv run ruff check
   $ uv run mypy
   $ uv run pytest

The tests read a response for ``pip`` recorded on 2026-12-24 (``tests/data/pip.json``); one test, marked
``network``, reads pypi.org (``pytest -m "not network"`` skips it).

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
