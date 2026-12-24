# Roadmap

1. Export `Package` from `pypilib` itself.
2. Make the command print more than the package name.
3. Sort `versions()` by release date.
4. Use `pypi_model` in `Package`, or remove it (nothing imports it or tests it).
5. Replace the live tests with recorded responses, keeping one live test.
6. A fresh reader given only the README uses the library with no guesses; fix what they guess.
7. Keep dependencies at their latest versions and the newest Python in CI.
8. Sweep open issues and PRs weekly until each has a disposition.
9. Mutation test the package and record the tool and baseline. Baseline 2026-12-24: cosmic-ray 8.9.0 on `src/pypilib`, 55 of 133 mutants killed (equivalent mutants not removed). Round 1 (de619ee): 61 of 133 killed, 72 survived. 33 survivors are annotation changes that survive only under 3.14+ deferred annotations (reasoned from the `eeclouds` check).
10. Publish to PyPI.
