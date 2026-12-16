# Review: Percentages and a winner

Reviewed: `d9ad614..b618c58`, by a fresh `code-reviewer` agent, 2026-12-16.
Verdict: approve; no Critical or Important findings. All 11 success criteria met.

| # | Severity | Where | Finding | Fix | Status |
|---|---|---|---|---|---|
| 1 | Suggestion | `app.py:56` | With a Hebrew option name the percentage is displayed before the name | Wrap the name in Unicode direction isolates (U+2068, U+2069) | fixed (`6e9bcc1`) |
| 2 | Suggestion | `tests/test_app.py` | No test fails if `<`, `~` or the case-insensitive `www` rule is removed from `plain()` | Add such an option to the arrows test | fixed (`7c62ab6`) |
| 3 | Suggestion | `sdlc/feat/percentages/plan.md:19` | The plan omits that a zero-width space also follows `<`, `>`, `-`, `~` | Update the sentence | fixed (`944e1e3`) |
| 4 | Suggestion | `tests/test_app.py` | Escaping rules are tested in the smoke test, which `CLAUDE.md` keeps for wiring | Move `plain()` to a pure module with unit tests, or keep as planned | won't fix: `plain()` is display-only, so it stays in the view |

## Re-review of the fixes

`b618c58..7c62ab6`, same reviewer: approve; nothing broken.

| # | Severity | Finding | Status |
|---|---|---|---|
| 5 | Suggestion | The plan did not record the direction isolates or the runs after the fixes | fixed |
| 6 | Suggestion | This file was out of date and uncommitted | fixed |

Observation, not a finding: a Hebrew name ending in punctuation can place it differently on the
vote button and on the result line.
