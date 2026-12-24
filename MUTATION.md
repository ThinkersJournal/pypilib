# Mutation survivors

Tool: cosmic-ray 8.9.0 on `src/pypilib` without `pypi_model`, rounds 3 and 4: 64 of 103 killed, 39 survived, all reasoned, not proven (one of the 39, the `author_email` `maxsplit`, is now killed by a new test; the other 38 are not re-run, so this is a partial rerun until a full run at the final SHA).

| Class | Count | Mutants | Reason |
|---|---|---|---|
| equivalent | 33 | annotation changes (includes those in `__main__.py`) | Survive only under 3.14+ deferred annotations |
| equivalent | 3 | `__name__` guard comparisons | Agree for the names Python gives the module (reasoned, not proven) |
| equivalent | 2 | `maxsplit=1` to `2` in `author`, `author_email` | Only the first piece is read |
| killed by a new test | 1 | `maxsplit=1` to `2`, third site (`author_email`, line 123) | The earlier note calling this "unreachable" was wrong. PyPI metadata is free text, so an address with two `<` can arrive. The result (the text after the first `<` up to the first `>`) is now pinned by `test_an_address_with_two_opening_brackets_keeps_what_follows_the_first`; checked by applying the mutation by hand, the test fails |
| unreachable | 0 | | |
| logging-only | 0 | | |
| needs-a-slow-test | 0 | | |
| needs-network | 0 | | |

