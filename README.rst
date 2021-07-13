pypilib
=======

|PyPI| |Python Version| |License|

|Read the Docs| |Tests| |Codecov|

|pre-commit| |Black|

.. |PyPI| image:: https://img.shields.io/pypi/v/pypilib.svg
   :target: https://pypi.org/project/pypilib/
   :alt: PyPI
.. |Python Version| image:: https://img.shields.io/pypi/pyversions/pypilib
   :target: https://pypi.org/project/pypilib
   :alt: Python Version
.. |License| image:: https://img.shields.io/pypi/l/pypilib
   :target: https://opensource.org/licenses/MIT
   :alt: License
.. |Read the Docs| image:: https://img.shields.io/readthedocs/pypilib/latest.svg?label=Read%20the%20Docs
   :target: https://pypilib.readthedocs.io/
   :alt: Read the documentation at https://pypilib.readthedocs.io/
.. |Tests| image:: https://github.com/ciresnave/pypilib/workflows/Tests/badge.svg
   :target: https://github.com/ciresnave/pypilib/actions?workflow=Tests
   :alt: Tests
.. |Codecov| image:: https://codecov.io/gh/ciresnave/pypilib/branch/main/graph/badge.svg
   :target: https://codecov.io/gh/ciresnave/pypilib
   :alt: Codecov
.. |pre-commit| image:: https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white
   :target: https://github.com/pre-commit/pre-commit
   :alt: pre-commit
.. |Black| image:: https://img.shields.io/badge/code%20style-black-000000.svg
   :target: https://github.com/psf/black
   :alt: Black


Features
--------

* TODO


Requirements
------------

* TODO


Installation
------------

You can install *pypilib* via pip_ from PyPI_:

.. code:: console

   $ pip install pypilib
   
Or, alternatively, you can use poetry_ to add it as a dependency:

.. code:: console

   $ poetry add pypilib


Usage
-----

Usage is very straightforward.  To retrieve an instance of the Package class containing a package's information you would use get_package().  For example, to retrieve info about pip:

.. code:: console

   >>> a_package = get_package("pip")
   
The instance of the Package class (in this case "a_package") has properties that provide a huge variety of information about the package.

.. code:: console

   >>> a_package.data
   
All data as returned from PyPi.  Normally, you would never need this yourself.

.. code:: console

   >>> a_package.versions
   
A list of versions, sorted by release date.

.. code:: console

   >>> a_package.version_downloads
   
A dictionary of version:download_count pairs.

.. code:: console

   >>> a_package.release_info
   
A list of all release versions sorted by upload time.

.. code:: console

   >>> a_package.version_dates
   
A dictionary of release:date pairs.

.. code:: console

   >>> a_package.downloads
   
Total download count.

.. code:: console

   >>> a_package.most_downloaded_version
   
A tuple containing the most downloaded version and the number of downloads.

.. code:: console

   >>> a_package.least_downloaded_version
   
A tuple containing the least downloaded version and the number of downloads.

.. code:: console

   >>> a_package.average_downloads
   
Average number of downloads per version.

.. code:: console

   >>> a_package.author
   
The author of the package.

.. code:: console

   >>> a_package.description
   
The description of the package.

.. code:: console

   >>> a_package.summary
   
A summary about the package.

.. code:: console

   >>> a_package.author_email
   
The email address listed for the author of the package.

.. code:: console

   >>> a_package.maintainer
   
The maintainer of the package.

.. code:: console

   >>> a_package.maintainer_email
   
The email address listed for the maintainer of the package.

.. code:: console

   >>> a_package.license
   
The license of the package.

.. code:: console

   >>> a_package.downloads_last_day
   
The number of downloads in the last day.

.. code:: console

   >>> a_package.downloads_last_week
   
The number of downloads in the last week.

.. code:: console

   >>> a_package.downloads_last_month
   
The number of downloads in the last month.

.. code:: console

   >>> a_package.package_url
   
The package URL.

.. code:: console

   >>> a_package.home_page
   
The package's home page.

.. code:: console

   >>> a_package.docs_url
   
The package's docs URL.


Contributing
------------

Contributions are very welcome.
To learn more, see the `Contributor Guide`_.


License
-------

Distributed under the terms of the `MIT license`_,
*pypilib* is free and open source software.


Issues
------

If you encounter any problems,
please `file an issue`_ along with a detailed description.


Credits
-------

A lot of the code that wraps PyPi's API was copied from `@sloria`_'s `pypi_cli`_.  If you need a command line interface to PyPi, give his a shot.

This project was generated from `@cjolowicz`_'s `Hypermodern Python Cookiecutter`_ template.

.. _@cjolowicz: https://github.com/cjolowicz
.. _Cookiecutter: https://github.com/audreyr/cookiecutter
.. _@sloria: https://github.com/sloria
.. _pypi_cli: https://github.com/sloria/pypi-cli
.. _MIT license: https://opensource.org/licenses/MIT
.. _PyPI: https://pypi.org/
.. _Hypermodern Python Cookiecutter: https://github.com/cjolowicz/cookiecutter-hypermodern-python
.. _file an issue: https://github.com/ciresnave/pypilib/issues
.. _poetry: https://python-poetry.org/
.. _pip: https://pip.pypa.io/
.. github-only
.. _Contributor Guide: CONTRIBUTING.rst
