# README claims changed on the feature branch, and the tests that hold them

Checked 2026-12-26 against `features` (not rebased onto `floor-313` yet). This file covers the README lines the feature branch changed or added; the floor branch's claims are in its own tests. Hand breaks: `.lane-state/pytools-breaks/hb-pypi.py`.

| README claim | Test |
| --- | --- |
| `Package`, `PackageError` and `NotFoundError` import from `pypilib` itself | `test_the_package_exports_its_public_names` (also `__all__`) |
| `versions()` is oldest first, dated by each version's earliest file | `test_versions_are_oldest_first_by_their_earliest_file` |
| Equal dates keep the index order; versions with no dated file come last, in index order | `test_versions_are_oldest_first_by_their_earliest_file` (1.5 and 1.6 tie; 3.0 has no files, 0.9 an undated one) |
| Times are compared as the strings the index sends | `test_times_are_compared_as_the_strings_the_index_sends` (red by hand when the sort key parses the time) |
| `release_dates()` has its versions in the order of `versions()` | `test_release_dates_follow_the_order_of_versions` |
| `pypilib <name>` prints the name line, then `version: `, `summary: `, `home page: `, `author: ` | `test_the_command_prints_the_name_line_then_version_summary_home_page_and_author` |
| Each of the four lines is empty if the index has no value | `test_the_command_prints_empty_values_for_missing_fields` |
| `python -m pypilib <name>` does the same | `test_running_the_module_starts_the_command` in `tests/test_annotations.py` (checks `--help` prints Usage; the output lines are the shared `main`) |

Untested: 0.
