# Mutation survivors

Tool: cosmic-ray 8.9.0 on `src/pypilib`, **full run** at `c144cb7` (`src` is unchanged since; later commits are docs and URLs), Python 3.14.7, per-mutant limit 60 s, baseline `pytest` passed first (60 tests): **103 listed, 76 killed, 27 survived, 0 timeouts, 0 without a test run.** Survivors read from the results database by file and line.

| Class | Count | Mutants | Reason |
|---|---|---|---|
| equivalent | 22 | the union operator (BitOr) replaced by another operator in the annotations `str | None` (`__main__.py` line 12, `pypilib.py` line 157; 11 each) | Annotations are not evaluated under 3.14 deferred annotations, so the mutant never runs (reasoned from the mutated line being an annotation) |
| equivalent | 3 | `==` to `<`, `<=`, `is` in `if __name__ == "__main__"` (`__main__.py` line 19) | The tests import the module by name, so every form is False; reasoned, not proven. A subprocess `python -m pypilib` test would kill `<` and `<=`; not added |
| equivalent | 2 | `maxsplit=1` to `2` in `author` and `author_email` (`pypilib.py` lines 108 and 123) | Only the first piece is read |
| logging-only | 0 | | |
| unreachable | 0 | | |
| needs-a-slow-test | 0 | | |
| needs-network | 0 | | |

The third `maxsplit` site (the text after the first `<`) is killed; its test is `test_an_address_with_two_opening_brackets_keeps_what_follows_the_first`, and it also failed when the mutation was applied by hand. Earlier rounds (3 and 4, partial reruns, 64 of 103 killed) are superseded by this run.

Counts at `c144cb7`; later commits to `2f84865` change only URLs in `pyproject.toml`, `CONTRIBUTING.rst`, `README.rst`, and `MUTATION.md` / `ROADMAP.md` (no `src`, no tests).

## Features branch (cosmic-ray 8.9.0, Python 3.14.7, baseline 73 passed)

Full run on `src/pypilib` at `34cf5e8`: **120 listed, 93 killed, 27 survived, 0 timeouts.**

| Class | Count | Mutants | Reason |
|---|---|---|---|
| annotation | 22 | `str \| None` (`__main__.py` line 12, `pypilib.py` line 171), 11 each | Annotations are not evaluated on Python 3.14 |
| `__name__` guard | 3 | `__main__.py` line 25 | Runs only as a script |
| equivalent | 2 | `maxsplit=1` to another number (`pypilib.py` lines 122 and 137) | Only the first piece (line 122) or the text up to the first `>` (line 137) is used (reasoned, not proven) |

Real gaps: 0. 22 + 3 + 2 = 27. The live-network test ran in the baseline.

Counts at `34cf5e8`; later commits: this file only (`git diff --stat 34cf5e8 HEAD`: `MUTATION.md`, 12 insertions). The 2 `maxsplit` survivors are reasoned equivalent, not proven.

## Rerun at the pushed head `39e650a` (2026-12-25)

cosmic-ray 8.9.0 on `src/pypilib`, Python 3.14.7, baseline 73 passed first: **120 listed, 93 killed, 27 survived, 0 timeouts**, the same counts as at `34cf5e8`. Survivors by file and line: 22 `X | None` annotations (`__main__.py` 12, `pypilib.py` 171; 11 each), 3 `__name__` guard (`__main__.py` 25), 2 `maxsplit` (`pypilib.py` 122, 137). Annotation survivors are reasoned equivalent (annotations are not evaluated on 3.14); not re-run on 3.13 here, but the eepythontools 3.13 run shows the same class is killed there.
