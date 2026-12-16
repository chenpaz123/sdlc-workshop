# Plan: Percentages and a winner

Spec: [spec.md](spec.md)

## Approach

Two pure functions in `poll/core.py`, and one loop in `app.py` that renders under the bar chart.

- `percentages(poll) -> dict[str, int]`: largest remainder in integer arithmetic
  (`divmod(votes * 100, total)`), so equal remainders compare exactly. A stable sort over
  `poll["options"]` gives the creation-order tie-break. Zero votes returns all zeros.
- `winners(poll) -> list[str]`: the options holding the highest vote count, in creation order.
  Empty when there are no votes. Uses counts, never percentages.
- `app.py`: one `st.text` line per option, in `tally(poll)` order. `st.text` does not parse
  Markdown or HTML (checked in the installed Streamlit 1.65.0), so names show as typed.
  Load the `developing-with-streamlit` skill before editing `app.py`.

- `app.py`: a small `plain(text)` helper that backslash-escapes ASCII punctuation and adds a
  zero-width space after an escaped `:`, `.`, `@`, `<`, `>`, `-` or `~` and between `www` and its dot, used for the
  question (`st.subheader`) and the radio (`format_func`, so the voted value stays raw).
  It lives in `app.py` because it is about display, not poll logic.

No new dependencies, and `poll/store.py` and `poll.json` do not change.

## Tasks

### Task 1: Each option shows its share

- Acceptance criteria: spec #1, #2, #3, #6 (shares), #7, #8 (without 🏆), #9, #10.
  A line reads `Pizza: 43% (3 votes)`, or `(1 vote)`.
- Test that proves it: in `tests/test_core.py`, written first: 3/2/2 gives 43/29/28; 1/1/1
  gives 34/33/33; the total is 100 for every three-option count from 0 to 6 except all zeros;
  zero votes gives all 0; the poll is not mutated. In `tests/test_app.py`, extend
  `test_create_a_poll_then_vote` to check `Pizza: 0% (0 votes)` and `Sushi: 100% (1 vote)`.
- Files: `poll/core.py`, `app.py`, `tests/test_core.py`, `tests/test_app.py`

### Task 2: The winner gets 🏆

- Acceptance criteria: spec #4, #5, #6 (no winner), #8 (with 🏆), #9, #10.
- Test that proves it: in `tests/test_core.py`, written first: a single leader; 3/3/1 marks
  both leaders; zero votes marks nobody; the poll is not mutated. In `tests/test_app.py`, the
  same test expects `🏆 Sushi: 100% (1 vote)` and no 🏆 on Pizza.
- Files: `poll/core.py`, `app.py`, `tests/test_core.py`, `tests/test_app.py`

### Task 3: Question and vote buttons show text as typed

- Acceptance criteria: spec #10, #11.
- Test that proves it: in `tests/test_app.py`, written first: create a poll whose question
  and options contain Markdown, check the escaped subheader and radio labels, vote, and
  check the vote is stored under the original option. Then a manual browser check of
  emphasis, link, image, `$`, `:smile:` and bare addresses, because `AppTest` does not render Markdown.
- Files: `app.py`, `tests/test_app.py`

## Risks

- Float remainders would break the tie-break on equal shares. Integer `divmod` avoids it, and
  the 1/1/4 test would catch it.
- Backslash escaping alone leaves bare web and e-mail addresses clickable; the zero-width
  spaces fix that (browser probe, 2026-12-16, Streamlit 1.65.0). They are copied along with
  text selected from the screen; stored values do not change. A Streamlit upgrade could
  change the rendering, and only the browser check would notice.

- Result lines wrap each name in U+2068 and U+2069 so Hebrew names keep their place. Text
  copied from those lines carries them too.

## SDLC command coverage

- [x] /sdlc:spec: approved 2026-12-16, revised the same day (criterion 11)
- [x] /sdlc:plan: 3 tasks
- [x] /sdlc:build: all 3 tasks
- [x] /sdlc:test: 11 criteria mapped, 6 gaps closed
- [x] /sdlc:review: 6 findings: 5 fixed, 1 won't fix
- [x] /sdlc:code-simplify: nothing to simplify

## Test evidence

- 2026-12-16 · task 1 RED · `uv run python -m pytest -q` → import error, no `percentages` (expected)
- 2026-12-16 · task 1 RED · `uv run python -m pytest tests/test_app.py -q` → 1 failed, 1 passed (expected)
- 2026-12-16 20:01 · task 1 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 22 passed, lint clean
- 2026-12-16 · task 2 RED · `uv run python -m pytest -q` → import error, no `winners` (expected)
- 2026-12-16 · task 2 RED · `uv run python -m pytest tests/test_app.py -q` → 1 failed, 1 passed (expected)
- 2026-12-16 20:07 · task 2 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 27 passed, lint clean
- 2026-12-16 · task 3 RED · `uv run python -m pytest -q` → 2 failed (expected)
- 2026-12-16 · task 3 review RED · `uv run python -m pytest -q` → 1 failed, arrows rewritten (expected)
- 2026-12-16 20:23 · task 3 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 29 passed, lint clean
- 2026-12-16 20:23 · task 3 browser check, Chrome, Streamlit 1.65.0: Markdown, link, image, `$`, `:smile:`, addresses and arrows shown as typed
- 2026-12-16 20:35 · gap pass GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 34 passed, lint clean; four deliberate breaks in a scratch copy each failed the suite
- 2026-12-16 21:24 · review fixes GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 34 passed, lint clean; Hebrew names checked in Chrome
- 2026-12-16 21:32 · simplify pass · `uv run python -m pytest -q && uv run python -m ruff check .` → 34 passed, lint clean; no code change
- 2026-12-16 21:34 · PR gate G4 · `uv run python -m pytest -q && uv run python -m ruff check .` → 34 passed, lint clean
