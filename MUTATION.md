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

## After new tests, at `38f7a59` (2026-12-25)

Two tests added in `tests/test_annotations.py`: every annotation on `Package` and on the command evaluates (Python 3.14 does not evaluate them at import, so no other test noticed a broken one), and `python -m pypilib --help` prints the usage. Each is red on its break by hand under 3.14 (`str ^ None` at `pypilib.py` 171 and `__main__.py` 12; `==` to `<` at `__main__.py` 25), where the earlier 72 tests stay green.

cosmic-ray 8.9.0 on `src/pypilib`, Python 3.14.7, baseline 77 passed first: **120 listed, 116 killed, 4 survived, 0 timeouts.** The 22 annotation mutants and the `<` guard mutant are now killed. The 4 left: `==` to `<=` and to `is` on the `__name__` guard (`__main__.py` 25: `<=` is true for equal strings, `is` is true for the interned `"__main__"`), and `maxsplit=1` to `2` at `pypilib.py` 122 and 137, where only element `[0]` of the split is read (the first `split("<")` in `author_email`, where `[1]` is read, is killed). Reasoned equivalent, not proven.

## Rebase note (2026-12-26)

The SHAs above are from before this branch was rebased onto main (\`2f345b3\`, the merged floor-313); they no longer exist on the branch. The counts at \`38f7a59\` (120 listed, 116 killed, 4 survived, 0 timeouts) cover \`src/pypilib\` as it is now: \`git diff 83938e1 85c4ce2 -- src\` (pre- and post-rebase heads) is empty. Later commits: tests (the floor's URL and timeout test, the upload-time string test), \`CLAIMS.md\` and docs; no \`src\`.

## Mutants listed per module (read 2026-12-27 from `cosmic-ray init` on `src/pypilib` at the `features` tree, before this commit; session database, not the earlier runs' reports, which were not kept)

Total 120. A file with 0 has no mutation site (only imports, docstrings, `pass`, or calls), so it is listed and has nothing to mutate; it is not skipped.

| file | mutants listed |
| --- | --- |
| `src/pypilib/__init__.py` | 0 |
| `src/pypilib/__main__.py` | 26 |
| `src/pypilib/pypilib.py` | 94 |

### The files with 0 mutants, with a control in the same command (2026-12-27 06:57Z)

`cosmic-ray init` on `src/pypilib` (timeout 60, `pytest -x -q`), then the count of `mutation_specs` rows per module path; the control module lists more than 0 in the same query. The earlier runs' own result databases were not kept, so this reads the listing, not those runs' reports.

```
(src/pypilib/__init__.py, 0)
control: (src/pypilib/pypilib.py, 94)
```

## Re-run at a96b7de (2026-12-27)

cosmic-ray 8.9.0 on `src/pypilib` (clean copy of the head), Python 3.14, 60 s per mutant, baseline pytest 11.9 s through `uv run` (passed first): **120 listed, 116 killed, 4 survived, 0 timeouts** (the results database says KILLED 116, SURVIVED 4; every worker outcome NORMAL). Survivors, read from the report diffs:

| Mutant | Line | Class |
|---|---|---|
| `maxsplit=1` to `2` in `author_email.split("<")` (in `author`) | `pypilib.py` 128 | equivalent, reasoned not proven: only element `[0]` is read, which is the same for any maxsplit >= 1 |
| `maxsplit=1` to `2` in `.split(">")` (in `author_email`) | `pypilib.py` 143 | equivalent, reasoned not proven: only element `[0]` is read |
| `==` to `<=` in `if __name__ == "__main__"` | `__main__.py` 29 | equivalent, reasoned not proven: the tests import the module, `__name__` is `pypilib.__main__`, and `"pypilib.__main__" <= "__main__"` is False like `==`; running `python -m pypilib` in a subprocess would tell |
| `==` to `is` in the same line | `__main__.py` 29 | equivalent, reasoned not proven: both are False when imported by name |

Real gaps: 0. The annotation survivors of the earlier run (22) did not appear in this run; I did not establish why. The earlier table above is kept for its history.
