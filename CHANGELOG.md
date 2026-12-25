# Changelog

## Unreleased

- **Breaking:** the minimum Python is now 3.13; 3.12 users stay on the previous release.
- **Breaking:** the `pypilib.pypi_model` module (and its `pydantic[email]` extra, `email`) is removed. The package provides `pypilib.pypilib` and the `pypilib` command, and has no extras.
