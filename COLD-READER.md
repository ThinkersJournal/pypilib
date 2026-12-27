# Cold-reader trial, second reader (2026-12-24)

Reader: a fresh model agent given the README text only, no tools, no code. It is a README trial. README text edited after it (below) is **untrialled**.

Guesses it reported, one line each (G = left to guess; **fixed** = README now says it; others left, with the reason):

1. Install brings which dependencies: **fixed** (Install names click, pydantic, requests; test).
2. `keys()` return type: left (the README says "a dictionary keys view").
3. `package["info"]` type: left (JSON value as parsed).
4. `versions()` order: left (stated: the index's order, not sorted).
5. Package-name case: left (stated: inserted as given; the index decides).
6. When the shared session is created: left (an implementation detail).
7. Custom client must have `.get`, not be a bare function: left (stated: "called as `get(url=..., timeout=...)`", an object with `get`).
8. Client without `status_code` never raises `NotFoundError`: left (stated: used if present).
9. `pypi` needs `{package_name}`: left (stated as `str.format(package_name=...)`).
10. Yanked files in `release_dates()`: left (the index's `files` are all listed).
11. Which methods return `""`, `None` or raise: left (each method's line says).
12. `project_urls` null or missing in `home_page()`: left (stated: null or missing counts as empty).
13. What `package_url()` is: left (the field the index sends).
14. Exact CLI output: left (stated: `<Package(name=...)>`).
15. Thread-safety of the shared session: left (not claimed).
16. 404 from a custom index: left (any 404 raises `NotFoundError`, stated).
17. Whether `Package` supports `in`, `len`, iteration: left (only `keys()` and `[]` are documented).
18. Non-JSON body and `requests.RequestException`: **fixed** (a JSON body that is not an object raises `ValidationError`, which the catch does not cover; test).

Found by the other pass, which was allowed to read the code (labelled as a code-access pass, not a README trial), and checked by running the code: `author()` is the text before the first `<` (**fixed**, test); `release_dates()` skips files without `packagetype` and `upload_time` can be `None` (**fixed**, test).

## Narrow check (Haiku, 2026-12-24)

Label: a narrow check of the 6 edited sentences only (text pasted, no tools), not a README trial. It found no conflict between them and these gaps, now answered in the README (the text after them is untrialled): `author()` when `author_email` has no `<` (gives `""`), when `author` is empty (falls through), and surrounding spaces (stripped), each with a test; iterating a `Package` ("do not iterate a Package"). Left: the default timeout value (the signature shows `time_out=5`); what a custom client returns (stated: an object with `json()`); two files of one type in a version (stated: the last wins).

Rounds 2 and 3 and the narrow check below were run across five repositories at once. A finding that names `eeclouds`, `rush`, `eepythontools` or `p2s` belongs to that repository's record, not this one's; the lines naming `pypilib` are this repository's.

## Round 2 (fresh Sonnet, README only, 2026-12-24)
Reader guesses were checked against the code; the answerable ones are now README sentences, each with a test that fails when the behaviour is changed by hand. Left: guesses the README already answers (the reader guessed right), vendor-side questions, and behaviour not worth a sentence (thread-safety of the shared session, `Retry-After` is stated not read). A round 3 is needed to confirm no answerable guess remains; the text edited after round 2 is untrialled.

## Round 3 (fresh Sonnet, README-only file, 2026-12-24; the reader opened a README-only copy with Read, not pasted text)
Again ~22-25 guesses each (the reader fills its cap). Fixed: contradictions the reader named (pypilib `summary()` wording; eepythontools exception bullet and TimeOut `TypeError` points; p2s "stops at that file" and `dynamic`); eeclouds passed-file name, order, empty file, safe YAML, Windows without `LOCALAPPDATA`; rush redirects. Left: guesses the README already answers, vendor-side questions (rush), and unimplemented commands (eeclouds). Not converged to "none": the cap of 25 means a reader never reports none while any marginal guess exists. The text edited after round 3 is untrialled.

## Stop rule and round counts (agreed with pm-ants 2026-12-24)
Stop when a round yields 0 new hard contradictions and every remaining guess is README-answered, vendor-side or unimplemented. Guesses per round (cap 25 per reader, round 1 reader capped differently): round 1 = 17, round 2 = 25, round 3 = 25. Text edited after round 3 gets a narrow Haiku check (labelled narrow), not a round 4.

## Narrow check after round 3 (Haiku, edited sentences only; not a README round)
Found and fixed in the README: ambiguous wording only (rush "your key" and how `retries` counts tries; eeclouds a null-only file (now stated, test added, RED on a hand break) and "any other system"; eepythontools naive-input failure points and the nesting-depth wording; pypilib which methods are excluded; p2s "that file" and Poetry's table named). The sentences changed by these fixes are untrialled.

## Round 4 (fresh Sonnet, README-only copy, 2026-12-27, at the `features` README)
Guesses 25 (the reader's cap), each checked against the code by a second Sonnet pass (read-only) and my own reading of the fixes. Kinds: A = README already answers, B = README silent and the code has a definite answer, C = implementation detail or vendor-side, D = README contradicts itself or the code. **A=14 B=6 C=5 D=0.** pypilib 2026-12-27 round on the README of `features`: B gaps left (README silent, code answers): NotFoundError message, which versions `versions()` lists, `repr` quoting, where the CLI's `version:` comes from and the exit status for a missing package, no `version()` method. Fixed: `author_email()` wording (it returns the text inside the first `<...>` pair, so `a@x, Bo <b@x>` gives `b@x`; the README had said "the first address"; test red by hand). Hard contradictions D=0.
Stop rule not met: B gaps remain, so this is "stopped at round 4, not converged" for the B gaps; no round 5 run. The two passes shared a method (both Sonnet), so agreement between them is not independent evidence.

### After round 4 (2026-12-27)
B gaps 10, 15, 20, 23, 24, 25 each now have a README sentence and a test red by hand (20 was already worded by the earlier fix). Round 5 on the new text not yet run.

### Round 5 (fresh Sonnet readers, README-only copy, then a second Sonnet code check; not independent), 2026-12-27
Round 5 (25 guesses; kinds A/B/C/D 17/5/2/1). D: the README said any other `{...}` in `pypi` raises KeyError (`{}` and `{0}` raise IndexError, an unmatched brace ValueError) - fixed with tests. B fixed: pydantic model and double JSON parse, dating by truthy `upload_time`, the exact `author_email()` bracket rule, `repr` raising KeyError, module vs console script. Round 6 not run.
Not converged: each round still finds new B gaps and, in two repos, a wrong README sentence (D); stopped at round 5 by this lane, not by the stop rule.

### Round 6 (fresh Sonnet readers, README-only copy, then a Sonnet code check; not independent), 2026-12-27
Round 6 (25 guesses; A/B/C/D 16/8/1/0). A = README already answers it or not a real doubt; B = README silent on behaviour a user needs; C = taste or not checkable; D = README sentence wrong against the code. B fixed: `client=None` raises AttributeError, `time_out` unvalidated, redirects/retries/non-404 statuses, live `keys()`, iteration yields field tuples, same-date wording, `str()` vs `repr`, CLI errors to stderr with empty stdout and exit 1. Each B/D has a test, red by hand. Round 7 not yet run.

### Round 7 (fresh Sonnet readers on the round-6 README, then a Sonnet code check; not independent), 2026-12-27
Round 7 (25 guesses; A/B/C/D 14/9/2/0 by the checker's own total (table rows 15/8/2)). Its B items were triaged afterwards: NEED (an error at the API boundary, a default, a unit, a return shape, a side effect) got a README sentence and a test red by hand; TRIVIA (a docstring or the README already answers it) were reclassified C with the reason. The two passes shared a method (both Sonnet).

### Round 8 (fresh Sonnet readers on the post-round-7 README, then a Sonnet code check; not independent), 2026-12-27
Round 8 (25 guesses by table row; A/B/C/D 11/3/11/0). Stopped at round 8, not converged; last edits not re-read. Round-8 B items are not fixed.
