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

Counts at `c144cb7`. `src` is unchanged since (`git diff c144cb7 HEAD -- src` is empty at the head this was written on, `535b0ce` plus this commit); tests were added after the run (the recorded-response fixture, README-claim tests, `tests/test_annotations.py` is on the feature branch only), so the baseline of 60 tests and the survivor classes describe `src`, not today's suite.
