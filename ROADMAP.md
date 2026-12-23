# Roadmap

1. Raise `NotFoundError` for a package the index does not have.
2. Pass `time_out` to the HTTP client.
3. Export `Package` from `pypilib` itself.
4. Make the command print more than the package name.
5. Sort `versions()` by release date.
6. Use `pypi_model` in `Package`, or remove it (nothing imports it or tests it).
7. Test against recorded responses, keeping one live test.
8. Publish to PyPI.
