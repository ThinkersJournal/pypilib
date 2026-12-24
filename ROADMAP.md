# Roadmap

1. Done (branch `features`): `Package`, `PackageError` and `NotFoundError` are exported from `pypilib`.
2. Done (branch `features`): the command prints the name line, then version, summary, home page and author.
3. Done (branch `features`): `versions()` is oldest first by each version's earliest dated file (undated last); `release_dates()` follows that order. Opinion: Breaking (the order of an existing result changes).
4. Done: `pypi_model` removed (it rejected real PyPI responses and nothing imported it).
5. Done: the 14 tests that read pip use a response recorded 2026-12-24 (`tests/data/pip.json`, the full pypi.org reply, 244 KB); one test, marked `network`, reads pypi.org. Suite offline (sockets blocked, `-m "not network"`): 67 passed; each of `test_versions` and `test_summary` fails when its method is broken by hand.
6. A fresh reader given only the README uses the library with no guesses; fix what they guess.
7. Keep dependencies at their latest versions and the newest Python in CI.
8. Sweep open issues and PRs weekly until each has a disposition.
9. Mutation test the package and record the tool and baseline. Baseline 2026-12-24: cosmic-ray 8.9.0 on `src/pypilib`, 55 of 133 mutants killed (equivalent mutants not removed). Round 1 (de619ee): 61 of 133 killed, 72 survived. 33 survivors are annotation changes that survive only under 3.14+ deferred annotations (reasoned from the `eeclouds` check). Round 2: without `pypi_model`, 61 of 103 killed, 42 survived. Rounds 3 and 4: 64 of 103 killed, 39 survived, all reasoned: 33 annotation changes, three `__name__` guard comparisons, and three `maxsplit=1` to `2` changes in `author` and `author_email` (two are equivalent because only the first piece is read; the third differs for an address with two `<`, now pinned by a test and killed). The survivors in `__main__.py` are annotation changes and three `__name__` guard comparisons that agree for the names Python gives the module (reasoned, not proven). **Full run at c144cb7 (Python 3.14.7): 103 listed, 76 killed, 27 survived, 0 timeouts; supersedes the rounds above; classes in MUTATION.md.**
10. Publish to PyPI.

Note (read 2026-12-24): the name `pypilib` exists on TestPyPI (https://test.pypi.org/pypi/pypilib/json, HTTP 200) and not on PyPI (https://pypi.org/pypi/pypilib/json, HTTP 404). They are separate indexes.
