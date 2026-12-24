# Mutation survivors

Tool: cosmic-ray 8.9.0 on `src/pypilib` without `pypi_model`, rounds 3 and 4: 64 of 103 killed, 39 survived, all reasoned.

| Class | Count | Mutants | Reason |
|---|---|---|---|
| equivalent | 33 | annotation changes (includes those in `__main__.py`) | Survive only under 3.14+ deferred annotations |
| equivalent | 3 | `__name__` guard comparisons | Agree for the names Python gives the module (reasoned, not proven) |
| equivalent | 2 | `maxsplit=1` to `2` in `author`, `author_email` | Only the first piece is read |
| unreachable | 1 | `maxsplit=1` to `2`, third site | Differs only for a malformed address with two `<`, which has no documented result; decide a result for that input or delete the branch |
| logging-only | 0 | | |
| needs-a-slow-test | 0 | | |
| needs-network | 0 | | |

