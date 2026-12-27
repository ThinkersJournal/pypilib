# Changelog

## Unreleased (the number is allocated at gate time)

- Docstrings now match the code: `Package` methods, `PackageError` and the command-line entry point. No behaviour change; 11 tests pin the claims.

## 0.4.0 - 2026-12-27 (allocated by pm-assist; Breaking: pre-1.0 minor bump)

- **Breaking:** `Package.versions()` now returns versions oldest first, by each version's earliest file with an `upload_time` (versions with no dated file come last, in index order); `release_dates()` follows that order. It was the index's order.
- `Package`, `PackageError` and `NotFoundError` can be imported from `pypilib` itself.
- `pypilib <name>` (and `python -m pypilib <name>`) prints `version:`, `summary:`, `home page:` and `author:` lines after the name line.
- `author_email()` returns the text between the first `<` and the first `>` after it.
- The README documents the `pypi` template errors (`KeyError`, `IndexError`, `ValueError`), `repr`, the exit status for a missing package and the other behaviours the new tests pin.

## 0.3.0 - 2026-12-26 (allocated by pm-assist; Breaking: pre-1.0 minor bump)

- **Breaking:** the minimum Python is now 3.13; 3.12 users stay on the previous release.
- **Breaking:** the `pypilib.pypi_model` module (and its `pydantic[email]` extra, `email`) is removed. The package provides `pypilib.pypilib` and the `pypilib` command, and has no extras.
